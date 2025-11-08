import modal
import os
from typing import List, Dict, Optional

app = modal.App("chromadb-service")

# Create volume for ChromaDB persistence
volume = modal.Volume.from_name("course-content-db", create_if_missing=True)

# Create image with ChromaDB and dependencies
image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install(
        "chromadb>=0.4.0",
        "sentence-transformers>=3.0.0", 
        "requests>=2.28.0",
        "fastapi>=0.100.0",
        "pydantic>=2.0.0",
    )
)

@app.cls(
    image=image,
    cpu=2.0,
    memory=4096,
    volumes={"/chroma_data": volume},
)
class ChromaDBService:
    def __enter__(self):
        import chromadb
        from chromadb.config import Settings
        
        # Create persistent ChromaDB client
        self.client = chromadb.PersistentClient(
            path="/chroma_data",
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get or create collection for course content
        self.collection = self.client.get_or_create_collection(
            name="course_content",
            metadata={"description": "Workshop transcripts and course materials"}
        )
        
        return self
    
    @modal.method()
    def add_documents(
        self, 
        documents: List[str], 
        embeddings: List[List[float]], 
        metadatas: List[Dict],
        ids: List[str]
    ) -> str:
        """Add documents with embeddings to ChromaDB"""
        try:
            self.collection.add(
                documents=documents,
                embeddings=embeddings, 
                metadatas=metadatas,
                ids=ids
            )
            return f"Successfully added {len(documents)} documents to ChromaDB"
        except Exception as e:
            return f"Error adding documents: {str(e)}"
    
    @modal.method()
    def search_documents(
        self, 
        query_embedding: List[float], 
        n_results: int = 5
    ) -> Dict:
        """Search for similar documents using embedding"""
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results
            )
            return {
                "documents": results["documents"][0] if results["documents"] else [],
                "metadatas": results["metadatas"][0] if results["metadatas"] else [],
                "distances": results["distances"][0] if results["distances"] else [],
                "ids": results["ids"][0] if results["ids"] else []
            }
        except Exception as e:
            return {"error": f"Search error: {str(e)}"}
    
    @modal.method()
    def get_collection_info(self) -> Dict:
        """Get information about the collection"""
        try:
            count = self.collection.count()
            return {
                "name": self.collection.name,
                "count": count,
                "metadata": self.collection.metadata
            }
        except Exception as e:
            return {"error": f"Info error: {str(e)}"}
    
    @modal.method()
    def delete_collection(self) -> str:
        """Delete the entire collection (useful for testing)"""
        try:
            self.client.delete_collection("course_content")
            return "Collection deleted successfully"
        except Exception as e:
            return f"Delete error: {str(e)}"

# Web endpoints for HTTP access
_chroma_client = None
_chroma_collection = None

def _get_collection():
    global _chroma_client, _chroma_collection
    if _chroma_collection is None:
        import chromadb
        from chromadb.config import Settings
        _chroma_client = chromadb.PersistentClient(
            path="/chroma_data",
            settings=Settings(anonymized_telemetry=False)
        )
        _chroma_collection = _chroma_client.get_or_create_collection(
            name="course_content",
            metadata={"description": "Workshop transcripts and course materials"}
        )
    return _chroma_collection

@app.function(image=image, volumes={"/chroma_data": volume})
@modal.fastapi_endpoint(method="POST")
def add_documents_endpoint(item: dict):
    """Web endpoint to add documents to ChromaDB"""
    collection = _get_collection()
    collection.add(
        documents=item["documents"],
        embeddings=item["embeddings"],
        metadatas=item["metadatas"],
        ids=item["ids"],
    )
    return {"result": "ok"}

@app.function(image=image, volumes={"/chroma_data": volume})
@modal.fastapi_endpoint(method="POST")
def search_documents_endpoint(item: dict):
    """Web endpoint to search documents in ChromaDB"""
    collection = _get_collection()
    n_results = item.get("n_results", 5)
    results = collection.query(
        query_embeddings=[item["query_embedding"]],
        n_results=n_results,
    )
    return {
        "documents": results["documents"][0] if results.get("documents") else [],
        "metadatas": results["metadatas"][0] if results.get("metadatas") else [],
        "distances": results["distances"][0] if results.get("distances") else [],
        "ids": results["ids"][0] if results.get("ids") else [],
    }

@app.function(image=image, volumes={"/chroma_data": volume})
@modal.fastapi_endpoint(method="GET")
def get_collection_info_endpoint():
    """Web endpoint to get collection information"""
    collection = _get_collection()
    return {
        "name": collection.name,
        "count": collection.count(),
        "metadata": collection.metadata,
    }

@app.function(image=image, volumes={"/chroma_data": volume})
def test_chromadb():
    """Test ChromaDB functionality"""
    service = ChromaDBService()
    
    # Test adding sample documents
    sample_docs = [
        "Modal is a cloud platform for running Python code",
        "ChromaDB is a vector database for embeddings", 
        "RAG combines retrieval and generation for better AI"
    ]
    
    # Create dummy embeddings (normally would come from embedding service)
    dummy_embeddings = [[0.1] * 384 for _ in sample_docs]
    
    metadatas = [
        {"source": "modal_docs", "topic": "platform"},
        {"source": "chromadb_docs", "topic": "database"}, 
        {"source": "rag_tutorial", "topic": "architecture"}
    ]
    
    ids = ["doc_1", "doc_2", "doc_3"]
    
    # Add documents
    add_result = service.add_documents(sample_docs, dummy_embeddings, metadatas, ids)
    print(f"Add result: {add_result}")
    
    # Get collection info
    info = service.get_collection_info()
    print(f"Collection info: {info}")
    
    # Search test
    query_embedding = [0.1] * 384
    search_results = service.search_documents(query_embedding, n_results=2)
    print(f"Search results: {search_results}")
    
    return "ChromaDB service test completed!"

if __name__ == "__main__":
    # For local testing
    with app.run():
        result = test_chromadb.remote()
        print(result)