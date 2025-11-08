import modal
import os
import re
from typing import List, Dict, Tuple
from pathlib import Path

app = modal.App("content-ingestion")

# Create image with necessary dependencies
image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install(
        "requests>=2.28.0",
    )
    .add_local_dir("content", remote_path="/content")
)

def parse_vtt_file(vtt_content: str) -> List[Dict]:
    """Parse VTT subtitle file and extract text with timestamps"""
    lines = vtt_content.strip().split('\n')
    entries = []
    current_entry = {}
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        # Skip WEBVTT header and empty lines
        if line == 'WEBVTT' or line == '':
            i += 1
            continue
            
        # Check if line is a timestamp (contains -->)
        if '-->' in line:
            current_entry['timestamp'] = line
            i += 1
            
            # Collect all text lines for this timestamp
            text_lines = []
            while i < len(lines) and lines[i].strip() != '' and '-->' not in lines[i]:
                text_line = lines[i].strip()
                # Remove speaker names (text before colon)
                if ':' in text_line:
                    # Keep speaker name for metadata
                    speaker, text = text_line.split(':', 1)
                    current_entry['speaker'] = speaker.strip()
                    text_lines.append(text.strip())
                else:
                    text_lines.append(text_line)
                i += 1
            
            current_entry['text'] = ' '.join(text_lines)
            if current_entry['text']:  # Only add if there's actual text
                entries.append(current_entry)
            current_entry = {}
        else:
            i += 1
    
    return entries

def chunk_transcript(entries: List[Dict], chunk_size: int = 5) -> List[Dict]:
    """Group transcript entries into larger chunks for better context"""
    chunks = []
    
    for i in range(0, len(entries), chunk_size):
        chunk_entries = entries[i:i + chunk_size]
        
        # Combine text from multiple entries
        combined_text = ' '.join([entry['text'] for entry in chunk_entries if entry['text']])
        
        # Get time range for the chunk
        start_time = chunk_entries[0]['timestamp'].split(' --> ')[0] if chunk_entries else "00:00:00"
        end_time = chunk_entries[-1]['timestamp'].split(' --> ')[1] if chunk_entries else "00:00:00"
        
        # Get unique speakers in this chunk
        speakers = list(set([entry.get('speaker', 'Unknown') for entry in chunk_entries if entry.get('speaker')]))
        
        chunks.append({
            'text': combined_text,
            'start_time': start_time,
            'end_time': end_time,
            'speakers': speakers,
            'entry_count': len(chunk_entries)
        })
    
    return chunks

@app.function(
    image=image,
    secrets=[modal.Secret.from_name("modal-secret")]
)
def ingest_transcripts():
    """Process all VTT files and prepare them for ChromaDB ingestion"""
    import requests
    
    # Get embedding service URL (you'll need to update this after deploying embedding service)
    EMBEDDING_SERVICE_URL = os.environ.get("EMBEDDING_SERVICE_URL", "")
    CHROMADB_SERVICE_URL = os.environ.get("CHROMADB_SERVICE_URL", "")
    
    transcript_dir = Path("/content/c4/transcripts")
    
    all_documents = []
    all_embeddings = []
    all_metadatas = []
    all_ids = []
    
    # Process each VTT file
    for vtt_file in transcript_dir.glob("*.vtt"):
        print(f"Processing {vtt_file.name}...")
        
        # Read VTT content
        with open(vtt_file, 'r', encoding='utf-8') as f:
            vtt_content = f.read()
        
        # Parse VTT entries
        entries = parse_vtt_file(vtt_content)
        print(f"  Found {len(entries)} transcript entries")
        
        # Create chunks for better context
        chunks = chunk_transcript(entries, chunk_size=5)
        print(f"  Created {len(chunks)} chunks")
        
        # Process each chunk
        for i, chunk in enumerate(chunks):
            if not chunk['text'].strip():
                continue
                
            # Prepare document text
            document = chunk['text']
            
            # Create metadata
            metadata = {
                'source_file': vtt_file.name,
                'cohort': 'c4',
                'content_type': 'transcript',
                'chunk_index': i,
                'start_time': chunk['start_time'],
                'end_time': chunk['end_time'],
                'speakers': ', '.join(chunk['speakers']),
                'entry_count': chunk['entry_count']
            }
            
            # Create unique ID
            doc_id = f"{vtt_file.stem}_chunk_{i}"
            
            all_documents.append(document)
            all_metadatas.append(metadata)
            all_ids.append(doc_id)
    
    print(f"\nTotal documents prepared: {len(all_documents)}")
    
    # Generate embeddings using embedding service
    print("Generating embeddings...")
    if not EMBEDDING_SERVICE_URL:
        print("ERROR: EMBEDDING_SERVICE_URL not set")
        return {"error": "EMBEDDING_SERVICE_URL environment variable required"}
    
    try:
        # Generate embeddings in batches for efficiency  
        batch_size = 10
        all_embeddings = []
        
        for i in range(0, len(all_documents), batch_size):
            batch_docs = all_documents[i:i + batch_size]
            
            response = requests.post(
                EMBEDDING_SERVICE_URL,
                json={"texts": batch_docs},
                timeout=60
            )
            
            if response.status_code != 200:
                return {"error": f"Embedding service error: {response.status_code} - {response.text}"}
            
            batch_embeddings = response.json()["embeddings"]
            all_embeddings.extend(batch_embeddings)
            
            print(f"  Generated embeddings for batch {i//batch_size + 1}/{(len(all_documents)-1)//batch_size + 1}")
        
        print(f"Generated {len(all_embeddings)} embeddings total")
        
        # Store in ChromaDB
        print("Storing in ChromaDB...")
        if not CHROMADB_SERVICE_URL:
            print("ERROR: CHROMADB_SERVICE_URL not set")
            return {"error": "CHROMADB_SERVICE_URL environment variable required"}
        
        response = requests.post(
            CHROMADB_SERVICE_URL,
            json={
                "documents": all_documents,
                "embeddings": all_embeddings,
                "metadatas": all_metadatas,
                "ids": all_ids
            },
            timeout=120
        )
        
        if response.status_code != 200:
            return {"error": f"ChromaDB service error: {response.status_code} - {response.text}"}
        
        chromadb_result = response.json()
        print(f"ChromaDB result: {chromadb_result}")
        
        return {
            "success": True,
            "documents_processed": len(all_documents),
            "embeddings_generated": len(all_embeddings), 
            "chromadb_result": chromadb_result,
            "files_processed": [f.name for f in transcript_dir.glob("*.vtt")]
        }
        
    except Exception as e:
        return {"error": f"Ingestion error: {str(e)}"}

@app.function(image=image)
def test_vtt_parsing():
    """Test VTT parsing with a single file"""
    transcript_dir = Path("/content/c4/transcripts")
    vtt_file = transcript_dir / "onboarding-1.vtt"
    
    if not vtt_file.exists():
        return f"File not found: {vtt_file}"
    
    # Read and parse
    with open(vtt_file, 'r', encoding='utf-8') as f:
        vtt_content = f.read()
    
    entries = parse_vtt_file(vtt_content)
    chunks = chunk_transcript(entries, chunk_size=3)
    
    return {
        "file": vtt_file.name,
        "total_entries": len(entries),
        "total_chunks": len(chunks),
        "sample_entry": entries[0] if entries else None,
        "sample_chunk": chunks[0] if chunks else None
    }

if __name__ == "__main__":
    # For local testing
    with app.run():
        # Test VTT parsing first
        test_result = test_vtt_parsing.remote()
        print("VTT Parsing Test Results:")
        print(test_result)
        
        print("\n" + "="*50 + "\n")
        
        # Test full ingestion
        ingestion_result = ingest_transcripts.remote()
        print("Ingestion Results:")
        print(ingestion_result)