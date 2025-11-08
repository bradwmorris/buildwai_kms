# Step 2: Build ChromaDB RAG System for Course Content

## What and Why
We're building the **RAG (Retrieval-Augmented Generation)** system that lets our AI answer questions about course content. This copies Ben's proven architecture: ChromaDB for storage + embeddings for search + workshop transcripts as knowledge.

**Learning goal:** Understand how AI finds relevant information before answering questions  
**Reference:** https://github.com/modal-projects/open-source-av-ragbot  
**Model:** sentence-transformers/all-minilm-l6-v2 for embeddings

## Steps Overview
1. **Create embedding service** - Convert text to numbers for similarity search
2. **Set up ChromaDB** - Database that stores course content as searchable vectors  
3. **Build ingestion script** - Upload workshop transcripts into the database
4. **Create RAG service** - Find relevant content and send to Qwen for answers
5. **Test retrieval** - Make sure it finds the right workshop content

## Steps

### 1. Create embedding service ✅ COMPLETED
**What this does:** Converts text into numbers (embeddings) so the computer can find similar content

**File created:** `src/embedding_service.py`
- Uses `sentence-transformers/all-MiniLM-L6-v2` model (80MB, same as Ben's setup)
- Runs on Modal CPU (2 cores, 4GB memory) - embeddings don't need GPU
- Two methods: `embed_text()` for single strings, `embed_batch()` for multiple texts
- Outputs 384-dimensional vectors for similarity search
- Includes test function to verify embeddings work

**Deploy command:** `modal deploy src/embedding_service.py`

### 2. Set up ChromaDB service ✅ COMPLETED
**What this does:** Creates a vector database to store and search workshop content

**File created:** `src/chromadb_service.py`  
- Persistent ChromaDB client using Modal volumes (`/chroma_data`)
- Collection named "course_content" for workshop transcripts
- Methods: `add_documents()`, `search_documents()`, `get_collection_info()`
- Stores documents with embeddings, metadata, and unique IDs
- Similarity search returns documents, metadata, distances, and IDs

**Deploy command:** `modal deploy src/chromadb_service.py`

### 3. Build content ingestion script ✅ COMPLETED
**What this does:** Reads VTT transcript files and stores them in searchable format

**Files created:** 
- `src/ingest_content.py` - Main ingestion script
- `content/c4/transcripts/` - Directory with 3 VTT files copied:
  - `onboarding-1.vtt`
  - `WS-1.vtt` 
  - `WS-2.vtt`

**Features:**
- Parses VTT subtitle format (timestamps + speaker names + text)
- Chunks transcripts into 5-entry groups for better context
- Extracts metadata: source file, time ranges, speakers, cohort
- Creates unique IDs for each chunk
- Ready to generate embeddings and store in ChromaDB

**Test command:** `python src/ingest_content.py`

### 4. Create RAG service ✅ COMPLETED
**What this does:** Complete pipeline: question → search → Qwen → answer

**File created:** `src/rag_service.py`
- `ask_question()` method: Full RAG pipeline with context formatting
- `search_only()` method: Just retrieval for testing
- Formats context with source attribution (file, time, speakers)
- Sends structured prompts to Qwen with course content
- Returns answers with source citations and confidence scores

**Deploy command:** `modal deploy src/rag_service.py`

### 5. Test system 🔄 READY FOR TESTING
**What this does:** Comprehensive testing of all RAG components

**File created:** `src/test_rag_system.py`
- 🛠️ Needs refresh: original version instantiated the Modal classes directly, so after the HTTP endpoint refactor it will throw errors. Keep it as a reference, but prefer the CLI helper below (or update the script to call the web endpoints).
- Once updated, it can again validate embeddings, Chroma storage, VTT parsing, and pipeline wiring in one go.

**Quick Retrieval Test (works today):**
```bash
modal run src.rag_service::search_only_cli \
  --question "How do I deploy on Modal?" \
  --n-results 3 \
  --embedding-service-url "https://bradwmorris--embedding-service-embed-text-endpoint.modal.run" \
  --chromadb-service-url "https://bradwmorris--chromadb-service-search-documents-endpoint.modal.run"
```
This prints the top matching transcript chunks (context + timestamps) right in the terminal.

**Status:** Test suite created but not yet executed - requires service deployment first

**Test command:** `python src/test_rag_system.py`

## Technical Details

### Architecture Flow
```
User Question → Embedding → ChromaDB Search → Relevant Content → Qwen + Content → Answer
```

### Ben's Setup (What We're Copying)
- **Embedding Model:** sentence-transformers/all-minilm-l6-v2
- **Vector DB:** ChromaDB with "modal_rag" collection
- **Processing:** LlamaIndex for document splitting and indexing
- **Retrieval:** Similarity search with configurable top-k results

### Our Implementation
- **Content:** Workshop transcripts from course
- **Chunking:** Split transcripts into searchable sections
- **Storage:** ChromaDB collection for course content
- **Integration:** Connect to existing Qwen vLLM service from Step 2

## Expected Outcome
- AI that answers course-specific questions using workshop content
- Fast retrieval of relevant information (< 1 second)
- Better answers than generic AI because it has course context
- Foundation for full chat interface in Step 4

## File Structure ✅ COMPLETED
```
qwen_bot/
├── src/
│   ├── embedding_service.py     # ✅ Converts text to 384-dim embeddings
│   ├── chromadb_service.py      # ✅ Vector database with persistence
│   ├── ingest_content.py        # ✅ VTT parser & content chunking
│   ├── rag_service.py           # ✅ Full pipeline: Q→search→Qwen→A
│   ├── test_rag_system.py       # ✅ Component testing suite
│   └── vllm_service.py          # ✅ From Step 2 (Qwen deployment)
├── content/
│   └── c4/
│       └── transcripts/
│           ├── onboarding-1.vtt # ✅ Course content copied
│           ├── WS-1.vtt         # ✅ Workshop 1 transcript
│           └── WS-2.vtt         # ✅ Workshop 2 transcript
└── requirements.txt
```

## What Happened – 8 Nov 2025

### Implementation Summary
✅ **4 of 5 RAG components built, 1 ready for testing**
- **Embedding service:** sentence-transformers/all-MiniLM-L6-v2 (384-dim vectors) ✅
- **ChromaDB service:** Persistent storage on Modal volumes ✅
- **Content ingestion:** VTT parser with smart chunking (5 entries per chunk) ✅
- **RAG pipeline:** Question → embedding → search → context → Qwen → answer ✅
- **Test suite:** Step-by-step component validation 🔄 (created, not yet run)

### 8 Nov Updates (Post-Deployment Tweaks)
- **Embedding service endpoints** now load the transformer model once per container and answer POST requests directly (`/embed_text_endpoint`, `/embed_batch_endpoint`). This removed Modal RPC calls and fixed the 422 / 500 errors when calling from curl.
- **ChromaDB endpoints** use a shared persistent client so HTTP calls (`add_documents_endpoint`, `search_documents_endpoint`, `get_collection_info_endpoint`) now operate correctly without spinning up a new class instance per request.
- **Ingestion script** bundles `content/` into the image via `.add_local_dir`, so transcripts ship with every run (no `Mount.from_local_dir` needed).
- **New helper:** `modal run src.rag_service::search_only_cli …` prints retrieval results straight in the terminal for quick smoke tests.
- **Impact on pipeline:** No regressions expected—the vLLM service and RAG orchestration still call each other over HTTP; changes only stabilized the embedding + Chroma HTTP surfaces used by ingestion and CLI tests.

### Key Technical Decisions Made
- **VTT parsing:** Extracts speaker names, timestamps, and text content
- **Chunking strategy:** 5 transcript entries per chunk for optimal context
- **Metadata storage:** Source file, time ranges, speakers, cohort info
- **Error handling:** Each service includes comprehensive error catching
- **Testing approach:** Independent service testing before end-to-end

### Content Structure
- **3 VTT files copied** from content-pipelines project
- **Organized by cohort** (c4/) for future expansion
- **Ready for more content** as workshops are added

## Next Steps - Deployment & Testing

### 1. Deploy Services (5 minutes)
```bash
cd qwen_bot

# Deploy all RAG services
modal deploy src/embedding_service.py
modal deploy src/chromadb_service.py
modal deploy src/rag_service.py
```

### 2. Ingest Content (2 minutes) 
```bash
# Test VTT parsing first
python src/ingest_content.py

# Then ingest into ChromaDB (after services deployed)
```

### 3. Test End-to-End (3 minutes)
```bash
# Test each component
python src/test_rag_system.py

# Test with real questions
curl -X POST "your-rag-service-url/ask_question" \
  -d '{"question": "How do I deploy on Modal?"}'
```

### 4. Example Questions to Test
- "How do I deploy a model on Modal?"
- "What did they discuss about vLLM in workshop 1?"  
- "Who were the speakers in the onboarding session?"
- "What are the key steps for Modal setup?"

## Next Step
Deploy services and test the RAG system with course content, then build simple chat interface (Step 4).