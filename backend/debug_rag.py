"""
Debug script to diagnose RAG issues.
"""

import logging
from vector_store import get_vector_store
from rag_engine import get_rag_engine
from config import settings

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def main():
    print("=" * 80)
    print("RAG SYSTEM DIAGNOSTIC")
    print("=" * 80)
    
    # Check vector store
    print("\n1. CHECKING VECTOR STORE...")
    vector_store = get_vector_store()
    doc_count = vector_store.get_collection_count()
    print(f"   ✓ Documents in vector store: {doc_count}")
    
    # Test query
    test_query = "What is Aarnav's experience?"
    print(f"\n2. TESTING QUERY: '{test_query}'")
    
    # Check similarity search
    print("\n3. CHECKING SIMILARITY SEARCH...")
    results = vector_store.similarity_search(test_query, k=5)
    print(f"   ✓ Found {len(results)} results")
    
    for i, result in enumerate(results, 1):
        print(f"\n   Result {i}:")
        print(f"   - Distance: {result['distance']:.4f}")
        print(f"   - Similarity Score: {1 - result['distance']:.4f}")
        print(f"   - Source: {result['metadata'].get('source', 'Unknown')}")
        print(f"   - Content Preview: {result['content'][:200]}...")
    
    # Check similarity threshold
    print(f"\n4. CHECKING SIMILARITY THRESHOLD...")
    print(f"   - Current threshold: {settings.SIMILARITY_THRESHOLD}")
    print(f"   - Distance threshold: {1 - settings.SIMILARITY_THRESHOLD}")
    
    filtered_results = [
        r for r in results 
        if r['distance'] <= (1 - settings.SIMILARITY_THRESHOLD)
    ]
    print(f"   ✓ Results passing threshold: {len(filtered_results)}")
    
    if len(filtered_results) == 0:
        print("\n   ⚠️  WARNING: No results pass the similarity threshold!")
        print("   This is likely why you're not getting answers.")
        print("\n   Recommendations:")
        print("   1. Lower the SIMILARITY_THRESHOLD in config.py (try 0.3 or 0.4)")
        print("   2. Check if your documents were properly indexed")
        print("   3. Try more specific queries")
    
    # Test RAG engine
    print("\n5. TESTING RAG ENGINE...")
    rag_engine = get_rag_engine()
    result = rag_engine.ask(test_query)
    
    print(f"\n   Answer: {result['answer']}")
    print(f"   Context used: {result['context_used']}")
    print(f"   Number of chunks: {result.get('num_chunks', 0)}")
    print(f"   Sources: {len(result['sources'])}")
    
    print("\n" + "=" * 80)
    print("DIAGNOSTIC COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    main()
