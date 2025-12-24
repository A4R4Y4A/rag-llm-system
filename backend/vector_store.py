"""
Vector database integration using ChromaDB for local storage.
All data is stored locally on your machine.
"""

import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Optional
import logging
from config import settings
from embeddings import get_embeddings

logger = logging.getLogger(__name__)

class VectorStore:
    """Manage document embeddings in ChromaDB."""
    
    def __init__(self):
        """Initialize ChromaDB client and collection."""
        logger.info(f"Initializing ChromaDB at {settings.CHROMA_PERSIST_DIR}")
        
        # Create ChromaDB client with local persistence
        self.client = chromadb.PersistentClient(
            path=settings.CHROMA_PERSIST_DIR,
            settings=ChromaSettings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=settings.CHROMA_COLLECTION_NAME,
            metadata={"description": "Document chunks for RAG"}
        )
        
        # Initialize embeddings
        self.embeddings = get_embeddings()
        
        logger.info(f"ChromaDB initialized with collection: {settings.CHROMA_COLLECTION_NAME}")
    
    def add_documents(
        self,
        texts: List[str],
        metadatas: Optional[List[Dict]] = None,
        ids: Optional[List[str]] = None
    ) -> None:
        """
        Add documents to the vector store.
        
        Args:
            texts: List of text chunks to add
            metadatas: Optional metadata for each chunk
            ids: Optional IDs for each chunk (auto-generated if not provided)
        """
        if not texts:
            logger.warning("No texts provided to add_documents")
            return
        
        # Generate embeddings locally
        embeddings = self.embeddings.embed_documents(texts)
        
        # Generate IDs if not provided
        if ids is None:
            import uuid
            ids = [str(uuid.uuid4()) for _ in texts]
        
        # Add to collection
        self.collection.add(
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas or [{} for _ in texts],
            ids=ids
        )
        
        logger.info(f"Added {len(texts)} documents to vector store")
    
    def similarity_search(
        self,
        query: str,
        k: int = None
    ) -> List[Dict]:
        """
        Search for similar documents.
        
        Args:
            query: Query text
            k: Number of results to return (default from settings)
            
        Returns:
            List of matching documents with metadata and scores
        """
        if k is None:
            k = settings.TOP_K_RESULTS
        
        # Generate query embedding locally
        query_embedding = self.embeddings.embed_query(query)
        
        # Search in ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=k
        )
        
        # Format results
        formatted_results = []
        if results['documents'] and results['documents'][0]:
            for i, doc in enumerate(results['documents'][0]):
                formatted_results.append({
                    'content': doc,
                    'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                    'distance': results['distances'][0][i] if results['distances'] else 0,
                    'id': results['ids'][0][i] if results['ids'] else None
                })
        
        logger.info(f"Found {len(formatted_results)} similar documents")
        return formatted_results
    
    def delete_collection(self) -> None:
        """Delete the entire collection."""
        self.client.delete_collection(settings.CHROMA_COLLECTION_NAME)
        logger.info("Collection deleted")
    
    def get_collection_count(self) -> int:
        """Get the number of documents in the collection."""
        return self.collection.count()
    
    def clear_collection(self) -> None:
        """Clear all documents from the collection."""
        # Delete and recreate collection
        self.client.delete_collection(settings.CHROMA_COLLECTION_NAME)
        self.collection = self.client.get_or_create_collection(
            name=settings.CHROMA_COLLECTION_NAME,
            metadata={"description": "Document chunks for RAG"}
        )
        logger.info("Collection cleared")

# Global vector store instance
_vector_store_instance = None

def get_vector_store() -> VectorStore:
    """Get or create the global vector store instance."""
    global _vector_store_instance
    if _vector_store_instance is None:
        _vector_store_instance = VectorStore()
    return _vector_store_instance
