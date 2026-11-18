from backend.retrieval.vector_retriever import (
    VectorRetriever,
)


retriever = VectorRetriever(
    top_k=5
)

results = retriever.retrieve(
    question="Where is the LLM initialized?",
    repo_id="test-codelens-repository",
)

print(
    f"\nRetrieved {len(results)} results\n"
)

for result in results:

    print("=" * 60)

    print(
        f"Score: {result['score']}"
    )

    print(
        f"File: {result['file']}"
    )

    print(
        f"Entity: "
        f"{result['entity_type']} "
        f"{result['entity_name']}"
    )

    print(
        f"Lines: "
        f"{result['start_line']}-"
        f"{result['end_line']}"
    )

    print(
        f"Language: "
        f"{result['language']}"
    )

    print(
        f"Content:\n"
        f"{result['content']}"
    )