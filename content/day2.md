## Step 2: ChromaDB RAG Build – What We Did

### Planning
1. Re-read the PRD to lock in the scope for embedding + Chroma + RAG work
2. Confirmed the existing branch and noted we just needed to execute the plan step by step

### Embedding Service (Modal CPU app)
1. Wrote `src/embedding_service.py` using the all-MiniLM-L6-v2 model
2. Added FastAPI endpoints so HTTP POST calls (`/embed_text_endpoint`, `/embed_batch_endpoint`) return embeddings immediately
3. Deployed with `modal deploy src/embedding_service.py`
4. Tested with curl → received a 384-length embedding vector in the terminal

### ChromaDB Service (Modal CPU app)
1. Created `src/chromadb_service.py` backed by a Modal volume called `course-content-db`
2. Added FastAPI routes for `add_documents`, `search_documents`, and `get_collection_info`
3. Deployed using `modal deploy src/chromadb_service.py`
4. Verified the endpoints returned clean JSON responses

### Transcript Ingestion
1. Updated `src/ingest_content.py` to package the `content/` folder directly into the Modal image (no manual mounts)
2. Parsed the VTT transcripts into 5-line chunks and collected metadata (file, time range, speakers)
3. Generated embeddings in batches of 10 and sent them to ChromaDB over HTTP
4. Ran `modal run src.ingest_content::ingest_transcripts` and saw 480 chunks stored successfully

### RAG Service Orchestrator
1. Tweaked `src/rag_service.py` so it fetches context from Chroma and calls Qwen via HTTP
2. Added pretty-print logging plus a helper function `search_only_cli` for quick terminal checks
3. Deployed via `modal deploy src/rag_service.py`
4. Ran `modal run src.rag_service::search_only_cli ...` and got matching transcript snippets in the terminal

### Documentation + Final Check
1. Added the exact retrieval test command to `docs/dev/2_chromadb-rag-setup.md`
2. Confirmed embedding, Chroma, ingestion, and RAG services all respond correctly
3. Verified `.env.services` holds the deployed URLs for future steps

### Result
- All RAG services are live on Modal
- 480 transcript chunks are indexed and searchable
- The terminal helper command returns relevant context instantly
- Ready to move on to the chat interface work
