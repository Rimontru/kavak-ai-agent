"""Optional RAG (Retrieval Augmented Generation) service."""
import os
from typing import List, Dict, Optional
from utils.logger import logger

# RAG is optional - only import if available
try:
    from openai import OpenAI
    RAG_AVAILABLE = True
except ImportError:
    RAG_AVAILABLE = False
    logger.warning("OpenAI not available for RAG")


class RAGService:
    """RAG service for semantic search in Kavak knowledge base."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize RAG service.
        
        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
        """
        if not RAG_AVAILABLE:
            raise ImportError("OpenAI is required for RAG service")
        
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key is required for RAG")
        
        self.client = OpenAI(api_key=self.api_key)
        self.embeddings_cache: Dict[str, List[float]] = {}
        self.documents: List[Dict] = []
        self._initialize_documents()
    
    def _initialize_documents(self):
        """Initialize documents from knowledge base."""
        from services.knowledge_base import KAVAK_KB
        
        for topic, entry in KAVAK_KB.items():
            self.documents.append({
                "id": topic,
                "title": entry["title"],
                "content": entry["content"],
                "topic": topic
            })
        
        logger.info(f"Initialized RAG with {len(self.documents)} documents")
    
    def _get_embedding(self, text: str) -> List[float]:
        """
        Get embedding for text (with caching).
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        if text in self.embeddings_cache:
            return self.embeddings_cache[text]
        
        try:
            response = self.client.embeddings.create(
                model="text-embedding-3-small",
                input=text
            )
            embedding = response.data[0].embedding
            self.embeddings_cache[text] = embedding
            return embedding
        except Exception as e:
            logger.error(f"Error getting embedding: {e}")
            return []
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """
        Calculate cosine similarity between two vectors.
        
        Args:
            vec1: First vector
            vec2: Second vector
            
        Returns:
            Similarity score (0-1)
        """
        if not vec1 or not vec2 or len(vec1) != len(vec2):
            return 0.0
        
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = sum(a * a for a in vec1) ** 0.5
        magnitude2 = sum(b * b for b in vec2) ** 0.5
        
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0
        
        return dot_product / (magnitude1 * magnitude2)
    
    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        """
        Search documents using semantic similarity.
        
        Args:
            query: Search query
            top_k: Number of results to return
            
        Returns:
            List of relevant documents with similarity scores
        """
        if not self.documents:
            return []
        
        # Get query embedding
        query_embedding = self._get_embedding(query)
        if not query_embedding:
            return []
        
        # Calculate similarities
        results = []
        for doc in self.documents:
            # Get document embedding (use title + content)
            doc_text = f"{doc['title']} {doc['content']}"
            doc_embedding = self._get_embedding(doc_text)
            
            if doc_embedding:
                similarity = self._cosine_similarity(query_embedding, doc_embedding)
                results.append({
                    "document": doc,
                    "similarity": similarity
                })
        
        # Sort by similarity and return top_k
        results.sort(key=lambda x: x["similarity"], reverse=True)
        return results[:top_k]
    
    def retrieve(self, query: str, top_k: int = 3) -> str:
        """
        Retrieve relevant information for a query.
        
        Args:
            query: Search query
            top_k: Number of documents to retrieve
            
        Returns:
            Combined text from relevant documents
        """
        results = self.search(query, top_k=top_k)
        
        if not results:
            return ""
        
        # Combine top results
        combined = []
        for result in results:
            doc = result["document"]
            combined.append(f"{doc['title']}\n{doc['content']}")
        
        return "\n\n".join(combined)


# Global RAG service instance (optional)
_rag_service: Optional[RAGService] = None


def get_rag_service() -> Optional[RAGService]:
    """Get or create RAG service instance (if available)."""
    global _rag_service
    if _rag_service is None and RAG_AVAILABLE:
        try:
            _rag_service = RAGService()
        except Exception as e:
            logger.warning(f"RAG service not available: {e}")
            return None
    return _rag_service

