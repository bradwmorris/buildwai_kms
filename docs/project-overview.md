# Project Overview & Implementation Plan

> **This is a living document** that evolves as we learn, experiment, and make decisions based on new information. Expect frequent updates as the project progresses.

> **Note:** This plan now focuses on copying Ben's proven RAG architecture from Modal's open-source voice bot, removing voice components.

## Architecture Reference
**Source:** https://github.com/modal-projects/open-source-av-ragbot  
**Blog:** https://modal.com/blog/low-latency-voice-bot

## Plain-English Game Plan
1. **Learn Modal fundamentals** - Manually download/upload Qwen3-4B model to understand volumes.
2. **Deploy vLLM service** on A10G GPU using uploaded model from volume.
3. **Set up backend database** - ChromaDB + embeddings for workshop transcripts.
4. **Build simple text chat interface** (no voice components initially).
5. **Implement evaluation system** - Simple logging dashboard with Pydantic Logfire.
6. **Add voice capabilities** - Integrate Pipecat framework for voice interaction.
7. **Expand content integration** - Ingest Discord Q&A, notebooks, and additional course materials.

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
3. **Set up backend database (ChromaDB)**  
   - Deploy ChromaDB service on Modal using Ben's architecture as reference
   - Configure all-minilm-l6-v2 embeddings for semantic search
   - Create ingestion script for workshop transcripts and course content
   - Test document search and retrieval accuracy
4. **Build text-only chat interface**  
   - Create Next.js frontend with chat UI
   - Implement hybrid routing: Modal RAG vs Claude/GPT APIs  
   - Deploy simple web interface without voice components
   - Test basic Q&A functionality
5. **Implement evaluation system**  
   - Integrate [Pydantic Logfire](https://logfire.pydantic.dev/) for observability
   - Set up custom dashboards for response quality metrics
   - Implement simple eval framework using [pydantic-evals](https://logfire.pydantic.dev/docs/guides/web-ui/evals/)
   - Track latency, costs, and response accuracy
6. **Add voice capabilities**  
   - Integrate [Pipecat framework](https://github.com/pipecat-ai/pipecat) for voice AI
   - Copy voice architecture from Ben's Modal voice bot
   - Implement STT/TTS pipeline with WebRTC support
   - Test voice-to-voice latency (<1 second target)
7. **Expand content integration**  
   - Ingest Discord Q&A conversations from course community
   - Add Jupyter notebook content parsing and indexing
   - Implement automated content refresh pipeline
   - Scale ChromaDB for larger document corpus

## Technical Architecture

**Current:** `User → Next.js → Claude/GPT APIs → Response`  
**Target:** `User → Next.js → [Route Choice] → Modal RAG System (Qwen3-4B + ChromaDB) OR Claude/GPT APIs → Response`

**Modal Services:**
- **vLLM inference server** - Qwen3-4B-Instruct-2507 on A10G GPU
- **ChromaDB embedding service** - all-minilm-l6-v2 for document search
- **Web interface** - Next.js chat UI with voice capabilities (Pipecat)
- **Evaluation dashboard** - Pydantic Logfire observability platform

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
    
    Step2 --> Step3[Step 3: Set up backend database<br/>ChromaDB + embeddings for workshop transcripts]
    
    Step3 --> Step4[Step 4: Build text chat interface<br/>Next.js UI with hybrid routing]
    
    Step4 --> Step5[Step 5: Implement evaluation system<br/>Pydantic Logfire dashboards & evals]
    
    Step5 --> Step6[Step 6: Add voice capabilities<br/>Pipecat framework integration]
    
    Step6 --> Step7[Step 7: Expand content integration<br/>Discord Q&A, notebooks, automated refresh]
    
    Step7 --> Complete([✅ Complete RAG + Voice System])
    
    %% Styling
    classDef stepBox fill:#ffffff,stroke:#000000,stroke-width:2px,color:#000000
    classDef completeBox fill:#ffffff,stroke:#000000,stroke-width:3px,color:#000000
    
    class Step1,Step2,Step3,Step4,Step5,Step6,Step7 stepBox
    class Complete completeBox
```


**Expanded Sources:**
- Discord Q&A conversations from course community
- Jupyter notebook content with code examples  
- Additional course materials and documentation
- Automated content refresh pipeline for real-time updates

---

*Note: This expanded plan builds upon Ben's proven Modal voice bot architecture while adding evaluation capabilities and broader content integration for a complete knowledge management system.*