import modal
from pathlib import Path
import re
from typing import List, Dict

app = modal.App("test-vtt-parsing")

# Simple image
image = modal.Image.debian_slim(python_version="3.11")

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

@app.function(image=image)
def test_vtt_parsing_local():
    """Test VTT parsing with embedded content"""
    
    # Read the actual content from your local files
    vtt_files = [
        "/Users/bradleymorris/Desktop/dev/BUILDWAI_KMS/qwen_bot/content/c4/transcripts/onboarding-1.vtt",
        "/Users/bradleymorris/Desktop/dev/BUILDWAI_KMS/qwen_bot/content/c4/transcripts/WS-1.vtt",
        "/Users/bradleymorris/Desktop/dev/BUILDWAI_KMS/qwen_bot/content/c4/transcripts/WS-2.vtt"
    ]
    
    results = {}
    
    for vtt_path in vtt_files:
        file_name = Path(vtt_path).name
        
        try:
            with open(vtt_path, 'r', encoding='utf-8') as f:
                vtt_content = f.read()
            
            # Parse entries
            entries = parse_vtt_content(vtt_content)
            
            results[file_name] = {
                "total_entries": len(entries),
                "sample_entries": entries[:3] if entries else [],
                "status": "success"
            }
            
        except Exception as e:
            results[file_name] = {
                "error": str(e),
                "status": "failed"
            }
    
    return results

if __name__ == "__main__":
    with app.run():
        results = test_vtt_parsing_local.remote()
        print("VTT Parsing Results:")
        for file_name, result in results.items():
            print(f"\n{file_name}:")
            if result["status"] == "success":
                print(f"  Total entries: {result['total_entries']}")
                print(f"  Sample entries: {len(result['sample_entries'])}")
                if result['sample_entries']:
                    print(f"  First entry: {result['sample_entries'][0]}")
            else:
                print(f"  Error: {result['error']}")