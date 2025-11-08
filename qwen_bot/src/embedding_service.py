import modal
import os
from typing import List

app = modal.App("embedding-service")

# Create image with sentence-transformers
image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install(
        "sentence-transformers>=3.0.0",
        "torch>=2.0.0",
        "fastapi>=0.100.0",
        "pydantic>=2.0.0",
    )
)

@app.cls(
    image=image,
    cpu=2.0,
    memory=4096,
)
class EmbeddingService:
    def __enter__(self):
        from sentence_transformers import SentenceTransformer
        
        # Load the same model Ben uses
        self.model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
        return self
    
    @modal.method()
    def embed_text(self, text: str) -> List[float]:
        """Convert single text string to embedding vector"""
        embedding = self.model.encode(text)
        return embedding.tolist()
    
    @modal.method()
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Convert multiple text strings to embedding vectors (more efficient)"""
        embeddings = self.model.encode(texts)
        return [embedding.tolist() for embedding in embeddings]

# Web endpoints for HTTP access
_model_singleton = None

def _get_model():
    global _model_singleton
    if _model_singleton is None:
        from sentence_transformers import SentenceTransformer
        _model_singleton = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
    return _model_singleton

@app.function(image=image)
@modal.fastapi_endpoint(method="POST")
def embed_text_endpoint(item: dict):
    """Web endpoint to convert single text to embedding"""
    model = _get_model()
    embedding = model.encode(item["text"]).tolist()
    return {"embedding": embedding, "dimensions": len(embedding)}

@app.function(image=image)
@modal.fastapi_endpoint(method="POST") 
def embed_batch_endpoint(item: dict):
    """Web endpoint to convert multiple texts to embeddings"""
    model = _get_model()
    embeddings = model.encode(item["texts"])
    embeddings = [emb.tolist() for emb in embeddings]
    return {"embeddings": embeddings, "count": len(embeddings)}

@app.function(image=image)
def test_embedding():
    """Test function to verify embeddings work"""
    service = EmbeddingService()
    
    # Test single embedding
    test_text = "How do I deploy a model on Modal?"
    embedding = service.embed_text(test_text)
    
    print(f"Text: {test_text}")
    print(f"Embedding length: {len(embedding)}")
    print(f"First 5 values: {embedding[:5]}")
    
    # Test batch embedding
    test_texts = [
        "Modal deployment tutorial",
        "ChromaDB vector database",
        "RAG retrieval system"
    ]
    batch_embeddings = service.embed_batch(test_texts)
    
    print(f"\nBatch embeddings count: {len(batch_embeddings)}")
    for i, text in enumerate(test_texts):
        print(f"  {text}: {len(batch_embeddings[i])} dimensions")
    
    return "Embedding service test completed successfully!"

if __name__ == "__main__":
    # For local testing
    with app.run():
        result = test_embedding.remote()
        print(result)