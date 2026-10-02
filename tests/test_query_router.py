from backend.rag.query_router import classify_query


questions = [
    "What classes are present?",
    "Which classes exist in this repository?",
    "What functions are present?",
    "List all files",
    "What imports are used?",
    "How does RAGPipeline work?",
    "Explain how Qdrant retrieval works.",
    "Why are embeddings used?",
]


for question in questions:
    result = classify_query(question)

    print(
        f"{question}\n"
        f"  -> {result}\n"
    )