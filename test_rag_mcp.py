"""
Test the RAG + MCP pipeline locally (no Cursor needed).
- Ensures the F1 FAQ collection exists in Qdrant; creates and fills it if not.
- Runs a sample query through the same logic as faq_retrieval_tool and prints the result.
Run: uv run test_rag_mcp.py
Requires: Qdrant running (e.g. docker run -p 6333:6333 -p 6334:6334 ... qdrant/qdrant)
"""

from rag2 import (
    load_faq_data,
    clean_and_split_faq,
    EmbeddingGenerator,
    VectorDatabase,
    SmartSearcher,
)


def ensure_f1_collection():
    """Create f1_faq_collection and populate it if it doesn't exist."""
    db = VectorDatabase("f1_faq_collection")
    if db._collection_exists():
        print("f1_faq_collection already exists.")
        return
    print("Creating and populating f1_faq_collection...")
    faq_text = load_faq_data()
    qa_pairs = clean_and_split_faq(faq_text)
    emb = EmbeddingGenerator(batch_size=32)
    emb.process_all_data(qa_pairs)
    db.create_storage_space()
    db.store_embeddings(emb)
    print("Done.\n")


def test_faq_retrieval(query: str = "Who governs F1 racing?"):
    """Run the same retrieval logic as the MCP faq_retrieval_tool."""
    db = VectorDatabase("f1_faq_collection")
    searcher = SmartSearcher(db, EmbeddingGenerator(batch_size=32))
    return searcher.find_similar_content(query)


if __name__ == "__main__":
    print("Testing RAG pipeline (MCP faq_retrieval_tool logic)\n")
    ensure_f1_collection()
    query = "Who governs F1 racing?"
    print(f"Query: {query}\n")
    result = test_faq_retrieval(query)
    print("Retrieved context:")
    print("-" * 50)
    print(result)
    print("-" * 50)
    print("\nIf you see relevant F1 FAQ text above, the RAG app is working.")
    print("Test in Cursor: Ctrl+L and ask e.g. 'Who governs F1?'")
