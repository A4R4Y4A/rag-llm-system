"""
RAG Engine - Core retrieval and generation logic.
Uses local Ollama LLM for answer generation.
"""

import logging
from typing import List, Dict, Optional
import ollama

from config import settings
from vector_store import get_vector_store

logger = logging.getLogger(__name__)

class RAGEngine:
    """Retrieval-Augmented Generation engine using local Ollama LLM."""
    
    def __init__(self):
        """Initialize the RAG engine."""
        self.vector_store = get_vector_store()
        logger.info(f"RAG Engine initialized with Ollama model: {settings.OLLAMA_MODEL}")
    
    def retrieve_context(self, query: str, k: int = None) -> List[Dict]:
        """
        Retrieve relevant context for a query.
        
        Args:
            query: User question
            k: Number of results to retrieve
            
        Returns:
            List of relevant document chunks
        """
        logger.info(f"Retrieving context for query: {query[:100]}...")
        results = self.vector_store.similarity_search(query, k=k)
        
        # Log similarity scores for debugging
        if results:
            logger.info(f"Top result distances: {[r.get('distance', 'N/A') for r in results[:3]]}")
        
        # ChromaDB returns squared Euclidean distance, not cosine similarity
        # The distance values can range from 0 to infinity
        # Lower distance = more similar
        # We rely on ChromaDB's ranking instead of manual threshold filtering
        filtered_results = results  # Return all top-k results
        
        logger.info(f"Retrieved {len(filtered_results)} relevant chunks (from {len(results)} total)")
        
        # Log sources for debugging
        if filtered_results:
            sources = [r['metadata'].get('source', 'Unknown') for r in filtered_results]
            logger.info(f"Sources found: {set(sources)}")
        
        return filtered_results
    
    def format_context(self, chunks: List[Dict]) -> str:
        """
        Format retrieved chunks into context string.
        
        Args:
            chunks: List of document chunks
            
        Returns:
            Formatted context string
        """
        if not chunks:
            return "No relevant context found."
        
        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            source = chunk['metadata'].get('source', 'Unknown')
            content = chunk['content']
            # Calculate similarity percentage
            similarity = (1 - chunk.get('distance', 0)) * 100
            context_parts.append(
                f"[Source {i}: {source} | Relevance: {similarity:.1f}%]\n{content}"
            )
        
        return "\n\n---\n\n".join(context_parts)
    
    def create_prompt(self, query: str, context: str) -> str:
        """
        Create a prompt for the LLM.
        
        Args:
            query: User question
            context: Retrieved context
            
        Returns:
            Formatted prompt
        """
        # Improved prompt with explicit instructions for accuracy
        prompt = f"""You are a helpful assistant that answers questions based ONLY on the provided context.

CRITICAL INSTRUCTIONS:
1. Answer ONLY using information from the context below
2. If the answer is not in the context, respond with: "I don't have enough information in the provided documents to answer this question."
3. Do NOT make assumptions or add information not present in the context
4. Be specific and cite which source your answer comes from
5. Quote relevant parts of the context when possible
6. If the context is unclear or contradictory, mention that

CONTEXT:
{context}

QUESTION: {query}

ANSWER (remember to only use the context above):"""
        
        return prompt
    
    def validate_answer(self, answer: str) -> tuple[str, bool]:
        """
        Validate the answer for potential hallucinations or uncertainty.
        
        Args:
            answer: Generated answer
            
        Returns:
            Tuple of (validated_answer, is_confident)
        """
        # Check for hallucination indicators
        uncertainty_phrases = [
            "i think", "i believe", "probably", "might be", "could be",
            "perhaps", "maybe", "it seems", "appears to be"
        ]
        
        answer_lower = answer.lower()
        is_uncertain = any(phrase in answer_lower for phrase in uncertainty_phrases)
        
        # Check if answer admits lack of information
        no_info_phrases = [
            "don't have enough information",
            "not in the context",
            "cannot answer",
            "no information"
        ]
        admits_no_info = any(phrase in answer_lower for phrase in no_info_phrases)
        
        if is_uncertain and not admits_no_info:
            warning = "\n\n⚠️ Note: This answer contains uncertain language. Please verify the information."
            return answer + warning, False
        
        return answer, not is_uncertain
    
    def generate_answer(self, prompt: str) -> str:
        """
        Generate an answer using local Ollama LLM.
        
        Args:
            prompt: Formatted prompt with context and question
            
        Returns:
            Generated answer
        """
        logger.info("Generating answer with Ollama...")
        
        try:
            import requests
            from requests.exceptions import Timeout, RequestException
            
            # Use requests with timeout to prevent infinite buffering
            response = requests.post(
                f"{settings.OLLAMA_BASE_URL}/api/generate",
                json={
                    "model": settings.OLLAMA_MODEL,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": settings.OLLAMA_TEMPERATURE,
                        "num_predict": settings.OLLAMA_MAX_TOKENS,
                    }
                },
                timeout=settings.OLLAMA_TIMEOUT
            )
            
            if response.status_code == 200:
                answer = response.json()['response']
                logger.info("Answer generated successfully")
                
                # Validate the answer
                validated_answer, is_confident = self.validate_answer(answer)
                if not is_confident:
                    logger.warning("Answer contains uncertainty indicators")
                
                return validated_answer
            else:
                error_msg = f"Ollama returned status {response.status_code}"
                logger.error(error_msg)
                return f"Error: {error_msg}. Please check if Ollama is running properly."
            
        except Timeout:
            logger.error(f"Ollama request timed out after {settings.OLLAMA_TIMEOUT} seconds")
            return f"The request timed out. The model might be too slow or not responding. Try using a smaller/faster model."
        except RequestException as e:
            logger.error(f"Connection error to Ollama: {e}")
            return f"Cannot connect to Ollama. Please make sure Ollama is running at {settings.OLLAMA_BASE_URL}"
        except Exception as e:
            logger.error(f"Error generating answer: {e}")
            return f"Error generating answer: {str(e)}. Please make sure Ollama is running and the model '{settings.OLLAMA_MODEL}' is available."
    
    def ask(self, query: str) -> Dict:
        """
        Answer a question using RAG.
        
        Args:
            query: User question
            
        Returns:
            Dictionary with answer and sources
        """
        logger.info(f"Processing question: {query}")
        
        # Retrieve relevant context
        chunks = self.retrieve_context(query)
        
        if not chunks:
            return {
                'answer': "I couldn't find any relevant information in the uploaded documents to answer your question. Please make sure you've uploaded documents related to your query.",
                'sources': [],
                'context_used': False
            }
        
        # Format context
        context = self.format_context(chunks)
        
        # Create prompt
        prompt = self.create_prompt(query, context)
        
        # Generate answer
        answer = self.generate_answer(prompt)
        
        # Extract sources
        sources = []
        for chunk in chunks:
            source_info = {
                'source': chunk['metadata'].get('source', 'Unknown'),
                'chunk_index': chunk['metadata'].get('chunk_index', 0),
                'content_preview': chunk['content'][:200] + "..." if len(chunk['content']) > 200 else chunk['content']
            }
            if source_info not in sources:
                sources.append(source_info)
        
        return {
            'answer': answer,
            'sources': sources,
            'context_used': True,
            'num_chunks': len(chunks)
        }

# Global RAG engine instance
_rag_engine_instance = None

def get_rag_engine() -> RAGEngine:
    """Get or create the global RAG engine instance."""
    global _rag_engine_instance
    if _rag_engine_instance is None:
        _rag_engine_instance = RAGEngine()
    return _rag_engine_instance
