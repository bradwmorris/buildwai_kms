# Step 1: Download and Deploy Qwen3-4B Model on Modal

## What and Why
We're learning Modal by manually downloading **Qwen3-4B-Instruct-2507** (8GB model) and uploading it to Modal volumes. This teaches you the complete workflow before we copy Ben's RAG architecture.

**Learning goal:** Understand Modal volumes, model downloads, and vLLM deployment  
**Reference:** https://github.com/modal-projects/open-source-av-ragbot  
**Model:** https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507

## Steps Overview
1. **Setup** - Install Python tools and create accounts
2. **Connect to services** - Log into Modal and HuggingFace 
3. **Download the AI model** - Get Qwen3-4B from the internet (~4GB)
4. **Upload to cloud storage** - Put model on Modal's servers
5. **Check it worked** - Verify upload and clean up your computer
6. **Deploy the service** - Make the AI run on a GPU and answer questions

## Steps

### 1. Set up your computer
**What this does:** Install Python tools and create a safe workspace
```bash
# Create project directory and navigate
mkdir modal-qwen-bot && cd modal-qwen-bot

# Create virtual environment for isolation
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies in isolated environment
pip install modal huggingface_hub python-dotenv

# Create .env file for environment variables
touch .env
```

**Add to .env file:**
```bash
# HuggingFace token (optional for public models)
HF_TOKEN=your_token_here

# Modal settings
MODAL_TOKEN_ID=your_modal_token_id
MODAL_TOKEN_SECRET=your_modal_token_secret
```

### 2. Connect to services
**What this does:** Log into Modal (cloud computer) and HuggingFace (model library)
```bash
# Set up Modal account (follow prompts)
modal token new

# Log into HuggingFace (optional - model is public)
huggingface-cli login
```

### 3. Download the AI model
**What this does:** Get the Qwen3-4B AI brain from the internet (only the important parts, saves space)
```bash
# Download only needed files (safetensors, config, tokenizer)
huggingface-cli download Qwen/Qwen3-4B-Instruct-2507 \
  --local-dir ./qwen3-4b-model \
  --local-dir-use-symlinks False \
  --include "*.safetensors" "*.json" "tokenizer.*"
```
**Why `--include`:** Downloads only model weights, config, and tokenizer files (saves bandwidth/storage)

### 4. Upload to cloud storage
**What this does:** Send the AI model to Modal's cloud servers so GPU can access it quickly
```bash
# Create volume for model storage
modal volume create qwen-model-vol

# Upload entire model directory to volume
modal volume put qwen-model-vol ./qwen3-4b-model /model
```

### 5. Check it worked
**What this does:** Make sure upload succeeded, then delete files from your computer to save space
```bash
# List volume contents to verify upload
modal volume ls qwen-model-vol

# Clean up local files (optional - save 8GB disk space)
rm -rf ./qwen3-4b-model
```

### 6. Deploy the service
**What this does:** Create a code file that tells the GPU how to run the AI model, then start it up

- Create `vllm_service.py` (the instructions for the GPU)
- Use A10G GPU (powerful computer chip perfect for AI)
- Deploy: `modal deploy vllm_service.py` (start the service)
- Test it works: send a question and get an answer

**Why virtual environment:** Isolates dependencies, prevents conflicts, follows Python best practices

## What Happened – 7 Nov 2025

### Timeline
• **Downloaded** Qwen3-4B model (4GB AI brain)
• **Uploaded** to Modal cloud storage  
• **Built** service code (150 lines with proxy)
• **Deployed** - but got errors (303 redirects)
• **Problem found** - Modal couldn't reuse containers
• **Fixed code** - simplified to 20 lines, direct serving
• **Success!** - AI now answers questions in 1-2 seconds

### The Fix
**Problem:** Complex proxy code blocked Modal from keeping service alive  
**Solution:** Let vLLM serve directly on port 8000 (no proxy needed)

### Quick Deploy & Test Commands
```bash
# Navigate to project and activate environment
cd qwen_bot
source venv/bin/activate

# Deploy the service
modal deploy src/vllm_service.py

# Test with a fun question
curl -X POST "https://bradwmorris--qwen-vllm-service-serve.modal.run/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -d '{"model": "qwen3-4b", "messages": [{"role": "user", "content": "What is the capital of France? - Silly, incorrect answers only"}], "max_tokens": 100}'
```

### Performance
• **Cold start:** 84 seconds (loads model into GPU memory)
• **Warm requests:** 1-2 seconds  
• **Cost:** Uses Modal credits instead of OpenAI/Claude APIs

### Next Step
Build RAG system so AI can answer questions about course content.