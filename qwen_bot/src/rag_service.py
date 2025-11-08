import modal
import os
import json
from typing import List, Dict, Optional

def _print_pretty(label: str, data):
    print(f"\n=== {label} ===")
    print(json.dumps(data, indent=2, ensure_ascii=False))
    print("=== END ===\n")

app = modal.App("rag-service")

# Create image with necessary dependencies
image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install(
        "requests>=2.28.0",
        "httpx>=0.24.0",
    )
)

@app.cls(
    image=image,
    cpu=2.0,
    memory=2048,
)
class RAGService:
    def __enter__(self):
        return self
    
    @modal.method()
    async def ask_question(
        self, 
        question: str, 
        n_results: int = 3,
        embedding_service_url: str = "",
        chromadb_service_url: str = "",
        qwen_service_url: str = ""
    ) -> Dict:
        """
        Complete RAG pipeline: question -> embedding -> search -> LLM -> answer
        """
        import httpx
        
        try:
            # Step 1: Convert question to embedding
            async with httpx.AsyncClient() as client:
                embed_response = await client.post(
                    f"{embedding_service_url}/embed_text_endpoint",
                    json={"text": question},
                    timeout=30.0
                )
                
                if embed_response.status_code != 200:
                    return {"error": f"Embedding service error: {embed_response.status_code}"}
                
                query_embedding = embed_response.json()["embedding"]
            
            # Step 2: Search ChromaDB for relevant content  
            async with httpx.AsyncClient() as client:
                search_response = await client.post(
                    f"{chromadb_service_url}/search_documents_endpoint",
                    json={
                        "query_embedding": query_embedding,
                        "n_results": n_results
                    },
                    timeout=30.0
                )
                
                if search_response.status_code != 200:
                    return {"error": f"ChromaDB service error: {search_response.status_code}"}
                
                search_results = search_response.json()
            
            # Step 3: Build context from retrieved documents
            context_docs = search_results.get("documents", [])
            context_metadata = search_results.get("metadatas", [])
            
            if not context_docs:
                _print_pretty("RAG Search Results", {
                    "question": question,
                    "documents": [],
                    "message": "No relevant documents found"
                })
                return {"error": "No relevant documents found"}
            
            # Format context for the LLM
            context_text = self._format_context(context_docs, context_metadata)
            
            # Step 4: Create prompt for Qwen
            system_prompt = """You are a helpful AI assistant for a software engineering course. Use the provided course content to answer questions accurately. If the answer isn't in the provided content, say so clearly."""
            
            full_prompt = f"""Context from course materials:
{context_text}

Question: {question}

Answer based on the course content above:"""
            
            # Step 5: Get answer from Qwen
            async with httpx.AsyncClient() as client:
                qwen_response = await client.post(
                    f"{qwen_service_url}/v1/chat/completions",
                    json={
                        "model": "qwen3-4b",
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": full_prompt}
                        ],
                        "max_tokens": 500,
                        "temperature": 0.7
                    },
                    headers={"Content-Type": "application/json"},
                    timeout=60.0
                )
                
                if qwen_response.status_code != 200:
                    return {"error": f"Qwen service error: {qwen_response.status_code}"}
                
                qwen_result = qwen_response.json()
                answer = qwen_result["choices"][0]["message"]["content"]
            
            # Return complete response
            response_payload = {
                "question": question,
                "answer": answer,
                "sources": self._format_sources(context_metadata),
                "context_used": len(context_docs),
                "retrieval_distances": search_results.get("distances", [])
            }
            _print_pretty("RAG Answer", response_payload)
            return response_payload
            
        except Exception as e:
            return {"error": f"RAG pipeline error: {str(e)}"}
    
    def _format_context(self, documents: List[str], metadatas: List[Dict]) -> str:
        """Format retrieved documents into context for the LLM"""
        formatted_chunks = []
        
        for i, (doc, meta) in enumerate(zip(documents, metadatas)):
            source = meta.get('source_file', 'Unknown')
            speakers = meta.get('speakers', 'Unknown')
            start_time = meta.get('start_time', '')
            
            chunk = f"""[Source: {source}, Time: {start_time}, Speakers: {speakers}]
{doc}"""
            formatted_chunks.append(chunk)
        
        return "\n\n---\n\n".join(formatted_chunks)
    
    def _format_sources(self, metadatas: List[Dict]) -> List[Dict]:
        """Format source information for the response"""
        sources = []
        for meta in metadatas:
            sources.append({
                "file": meta.get('source_file', 'Unknown'),
                "time_range": f"{meta.get('start_time', '')} - {meta.get('end_time', '')}",
                "speakers": meta.get('speakers', 'Unknown'),
                "cohort": meta.get('cohort', 'Unknown')
            })
        return sources
    
    @modal.method()
    async def search_only(
        self, 
        question: str, 
        n_results: int = 5,
        embedding_service_url: str = "",
        chromadb_service_url: str = ""
    ) -> Dict:
        """Just do retrieval without LLM generation (useful for testing)"""
        import httpx
        
        try:
            # Convert question to embedding
            async with httpx.AsyncClient() as client:
                embed_response = await client.post(
                    f"{embedding_service_url}/embed_text_endpoint",
                    json={"text": question},
                    timeout=30.0
                )
                
                if embed_response.status_code != 200:
                    return {"error": f"Embedding service error: {embed_response.status_code}"}
                
                query_embedding = embed_response.json()["embedding"]
            
            # Search ChromaDB
            async with httpx.AsyncClient() as client:
                search_response = await client.post(
                    f"{chromadb_service_url}/search_documents_endpoint",
                    json={
                        "query_embedding": query_embedding,
                        "n_results": n_results
                    },
                    timeout=30.0
                )
                
                if search_response.status_code != 200:
                    return {"error": f"ChromaDB service error: {search_response.status_code}"}
                
                search_results = search_response.json()
            
            formatted_response = {
                "question": question,
                "documents": search_results.get("documents", []),
                "sources": self._format_sources(search_results.get("metadatas", [])),
                "distances": search_results.get("distances", [])
            }
            _print_pretty("RAG Search Results", formatted_response)
            return formatted_response
            
        except Exception as e:
            return {"error": f"Search error: {str(e)}"}

@app.function(image=image)
def test_rag_pipeline():
    """Test the RAG pipeline with dummy URLs"""
    service = RAGService()
    
    # These would be your actual deployed service URLs
    test_urls = {
        "embedding_service_url": "https://your-embedding-service.modal.run",
        "chromadb_service_url": "https://your-chromadb-service.modal.run", 
        "qwen_service_url": "https://your-qwen-service.modal.run"
    }
    
    test_question = "How do I deploy a model on Modal?"
    
    print(f"Testing RAG pipeline with question: '{test_question}'")
    print("Note: This will fail until services are deployed and URLs are updated")
    
    return {
        "test_question": test_question,
        "required_services": list(test_urls.keys()),
        "status": "Ready for testing once services are deployed"
    }


@app.function(image=image)
def search_only_cli(
    question: str,
    n_results: int = 3,
    embedding_service_url: str = "",
    chromadb_service_url: str = ""
) -> str:
    """Convenience wrapper to run retrieval and print output directly."""
    import requests

    if not question:
        raise ValueError("question is required")
    if not embedding_service_url or not chromadb_service_url:
        raise ValueError("Both embedding_service_url and chromadb_service_url are required")

    embed_resp = requests.post(
        embedding_service_url,
        json={"text": question},
        timeout=30,
    )
    embed_resp.raise_for_status()
    query_embedding = embed_resp.json()["embedding"]

    search_resp = requests.post(
        chromadb_service_url,
        json={
            "query_embedding": query_embedding,
            "n_results": n_results,
        },
        timeout=30,
    )
    search_resp.raise_for_status()
    service = RAGService()
    raw = search_resp.json()
    result = {
        "question": question,
        "documents": raw.get("documents", []),
        "sources": service._format_sources(raw.get("metadatas", [])),
        "distances": raw.get("distances", []),
    }

    print(json.dumps(result, indent=2, ensure_ascii=False))
    return json.dumps(result)

if __name__ == "__main__":
    # For local testing
    with app.run():
        result = test_rag_pipeline.remote()
        print(result)