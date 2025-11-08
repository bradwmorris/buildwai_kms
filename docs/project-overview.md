# Project Overview & Implementation Plan

> **This is a living document** that evolves as we learn, experiment, and make decisions based on new information. Expect frequent updates as the project progresses.

> **Note:** This plan now focuses on copying Ben's proven RAG architecture from Modal's open-source voice bot, removing voice components.

## Architecture Reference
**Source:** https://github.com/modal-projects/open-source-av-ragbot  
**Blog:** https://modal.com/blog/low-latency-voice-bot

## Plain-English Game Plan
1. **Learn Modal fundamentals** - Manually download/upload Qwen3-4B model to understand volumes.
2. **Deploy vLLM service** on A10G GPU using uploaded model from volume.
3. **Copy Ben's RAG setup** - ChromaDB + embeddings for workshop transcripts.
4. **Build simple text chat interface** (no voice components from Ben's original).
5. **Test RAG system** and compare against Claude/GPT responses.

## Step-by-Step Checklist
1. **Learn Modal with manual model deployment**  
   - `pip install modal huggingface_hub` → `modal token new`
   - Download Qwen3-4B locally: `huggingface-cli download Qwen/Qwen3-4B-Instruct-2507 --local-dir ./qwen3-4b-model --local-dir-use-symlinks False --include "*.safetensors" "*.json" "tokenizer.*"`
   - Note: `--include` keeps payload to needed files only (saves bandwidth/storage)
   - Create volume and upload: `modal volume create qwen-model-vol` → `modal volume put`
   - **Learning goal:** Understand Modal volumes and large file handling
2. **Deploy vLLM with uploaded model**  
   - Create vLLM service that mounts volume at `/model`
   - Use Qwen3-4B-Instruct-2507 from volume (not direct HF download)
   - **Important:** vLLM ≥0.10 (Ben used 0.10.1.1) must be pointed at `/model` when volume is mounted
   - Deploy on A10G GPU: `modal deploy vllm_service.py`
   - Test endpoint: `curl https://.../v1/chat/completions`
3. **Set up ChromaDB for workshop transcripts**  
   - Copy embedding service from Ben's repo (uses all-minilm-l6-v2)
   - Create ingestion script for course content
   - Test document search and retrieval
4. **Build text-only chat interface**  
   - Remove voice components (STT/TTS) from Ben's frontend
   - Keep the chat logic and RAG integration
   - Deploy simple web interface
5. **Test and compare**  
   - Test RAG responses vs Claude/GPT
   - Monitor latency and costs in Modal dashboard
   - Document performance and quality differences

## Technical Architecture

**Current:** `User → Next.js → Claude/GPT APIs → Response`  
**Target:** `User → Next.js → [Route Choice] → Modal RAG System (Qwen3-4B + ChromaDB) OR Claude/GPT APIs → Response`

**Modal Services:**
- **vLLM inference server** - Qwen3-4B-Instruct-2507 on A10G GPU
- **ChromaDB embedding service** - all-minilm-l6-v2 for document search
- **Simple web interface** - Text chat without voice components

## Model Details
- **LLM:** Qwen3-4B-Instruct-2507 (4B parameters)
- **Embeddings:** all-minilm-l6-v2
- **GPU:** A10G (24GB VRAM - perfect for 4B model)
- **Framework:** vLLM for inference, ChromaDB for RAG

## Performance Expectations
- **Model size:** ~4B parameters (fits comfortably on A10G)
- **Latency:** Similar to Ben's voice bot (~1 second for text-only)
- **Cost:** Lower than Claude/GPT for high-volume usage
- **Quality:** Comparable for course-specific queries with RAG

## Build-in-Public Strategy
Document everything - successes, failures, debugging sessions. Share cost transparency, performance metrics, and lessons learned. Reference Ben's work and Modal team support.

---

## Implementation Flow Diagram

```mermaid
flowchart TD
    Start([Start Project]) --> Step1[Step 1: Learn Modal fundamentals<br/>Manually download/upload Qwen3-4B model]
    
    Step1 --> Step2[Step 2: Deploy vLLM service<br/>on A10G GPU using uploaded model]
    
    Step2 --> Step3[Step 3: Copy Ben's RAG setup<br/>ChromaDB + embeddings for workshop transcripts]
    
    Step3 --> Step4[Step 4: Build simple text chat interface<br/>no voice components from Ben's original]
    
    Step4 --> Step5[Step 5: Test RAG system<br/>compare against Claude/GPT responses]
    
    Step5 --> Complete([✅ Working RAG System])
    
    %% Styling
    classDef stepBox fill:#ffffff,stroke:#000000,stroke-width:2px,color:#000000
    classDef completeBox fill:#ffffff,stroke:#000000,stroke-width:3px,color:#000000
    
    class Step1,Step2,Step3,Step4,Step5 stepBox
    class Complete completeBox
```

### Key Decision Points & Dependencies

**Step 1 → Step 2**: Must successfully upload model and understand volume mounting before proceeding  
**Step 2 → Step 3**: Need working vLLM endpoint before adding RAG layer  
**Step 3 → Step 4**: RAG retrieval must work before building chat interface  
**Step 4 → Step 5**: Complete system needed for meaningful testing  

### Critical Success Factors
- **Model compatibility**: vLLM ≥0.10 + Qwen3-4B-Instruct-2507
- **GPU sizing**: A10G (24GB) sufficient for 4B parameter model
- **Volume mounting**: Correct path mapping `/model` in vLLM service
- **RAG quality**: Embedding accuracy for workshop content retrieval

---

*Note: This plan leverages Ben's proven architecture to reduce implementation risk and development time.*