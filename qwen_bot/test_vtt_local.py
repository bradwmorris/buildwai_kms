#!/usr/bin/env python3

"""
Simple local test of VTT parsing before deploying to Modal
"""

from pathlib import Path
import re
from typing import List, Dict

def parse_vtt_content(vtt_content: str) -> List[Dict]:
    """Parse VTT subtitle content and extract text with timestamps"""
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

def main():
    """Test VTT parsing locally"""
    print("Testing VTT Parsing Locally...")
    print("=" * 50)
    
    vtt_files = [
        "content/c4/transcripts/onboarding-1.vtt",
        "content/c4/transcripts/WS-1.vtt", 
        "content/c4/transcripts/WS-2.vtt"
    ]
    
    all_results = {}
    total_entries = 0
    total_chunks = 0
    
    for vtt_path in vtt_files:
        file_path = Path(vtt_path)
        print(f"\nProcessing: {file_path.name}")
        
        if not file_path.exists():
            print(f"  ❌ File not found: {file_path}")
            continue
            
        try:
            # Read VTT content
            with open(file_path, 'r', encoding='utf-8') as f:
                vtt_content = f.read()
            
            # Parse entries
            entries = parse_vtt_content(vtt_content)
            print(f"  📄 Found {len(entries)} transcript entries")
            
            # Create chunks
            chunks = chunk_transcript(entries, chunk_size=5)
            print(f"  📦 Created {len(chunks)} chunks")
            
            # Show sample
            if entries:
                print(f"  📝 Sample entry: {entries[0]['text'][:100]}...")
            if chunks:
                print(f"  📦 Sample chunk: {len(chunks[0]['text'])} chars, {chunks[0]['entry_count']} entries")
            
            all_results[file_path.name] = {
                "entries": len(entries),
                "chunks": len(chunks),
                "sample_entry": entries[0] if entries else None,
                "sample_chunk": chunks[0] if chunks else None
            }
            
            total_entries += len(entries)
            total_chunks += len(chunks)
            
        except Exception as e:
            print(f"  ❌ Error: {str(e)}")
            all_results[file_path.name] = {"error": str(e)}
    
    print(f"\n" + "=" * 50)
    print(f"📊 SUMMARY:")
    print(f"  Total entries: {total_entries}")
    print(f"  Total chunks: {total_chunks}")
    print(f"  Files processed: {len([r for r in all_results.values() if 'error' not in r])}")
    print(f"  Files with errors: {len([r for r in all_results.values() if 'error' in r])}")
    
    if total_chunks > 0:
        print(f"\n✅ VTT parsing works! Ready for Modal deployment.")
    else:
        print(f"\n❌ No content parsed. Check VTT files.")
    
    return all_results

if __name__ == "__main__":
    results = main()