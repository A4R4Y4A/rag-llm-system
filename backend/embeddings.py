"""
Local embedding generation using sentence-transformers.
No API calls required - everything runs locally!
"""

from sentence_transformers import SentenceTransformer
from typing import List
import logging
from config import settings

logger = logging.getLogger(__name__)

class LocalEmbeddings:
    """Generate embeddings locally using sentence-transformers."""
    
    def __init__(self):
        """Initialize the local embedding model."""
        logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
        self.model = SentenceTransformer(
            settings.EMBEDDING_MODEL,
            device=settings.EMBEDDING_DEVICE
        )
        logger.info("Embedding model loaded successfully")
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of documents.
        
        Args:
            texts: List of text strings to embed
            
        Returns:
            List of embedding vectors
        """
        logger.info(f"Generating embeddings for {len(texts)} documents")
        embeddings = self.model.encode(
            texts,
            show_progress_bar=True,
            convert_to_numpy=True
        )
        return embeddings.tolist()
    
    def embed_query(self, text: str) -> List[float]:
        """
        Generate embedding for a single query.
        
        Args:
            text: Query text to embed
            
        Returns:
            Embedding vector
        """
        logger.info("Generating embedding for query")
        embedding = self.model.encode(
            text,
            convert_to_numpy=True
        )
        return embedding.tolist()
    
    def get_embedding_dimension(self) -> int:
        """Get the dimension of the embedding vectors."""
        return self.model.get_sentence_embedding_dimension()

# Global embeddings instance
_embeddings_instance = None

def get_embeddings() -> LocalEmbeddings:
    """Get or create the global embeddings instance."""
    global _embeddings_instance
    if _embeddings_instance is None:
        _embeddings_instance = LocalEmbeddings()
    return _embeddings_instance
