from backend.retrieval.hybrid_retriever import HybridRetriever


REPO_ID = "test-codelens-repository"


retriever = HybridRetriever(
    vector_top_k=5
)


question = "What does login call?"


print("=" * 60)
print("HYBRID RETRIEVER TEST")
print("=" * 60)

print(f"Question: {question}")
print(f"Repository ID: {REPO_ID}")

results = retriever.retrieve(
    question=question,
    repo_id=REPO_ID,
)

print("\n--- VECTOR RESULTS ---")

for result in results["vector_results"]:
    print(
        f"{result['entity_name']} "
        f"({result['entity_type']}) "
        f"-> score={result['score']:.4f}"
    )


print("\n--- GRAPH RESULTS ---")

for result in results["graph_results"]:
    print(result)


print("\n--- SUMMARY ---")

print(
    f"Vector results: "
    f"{len(results['vector_results'])}"
)

print(
    f"Graph results: "
    f"{len(results['graph_results'])}"
)


retriever.close()

print("\n✅ Hybrid retrieval test completed")