from backend.vectorstore.qdrant_store import CodeVectorStore
from backend.embeddings.embedding_model import CodeEmbeddingModel

store = CodeVectorStore()

embedding_model = CodeEmbeddingModel()

query = "How does the user authentication work?"

query_vector = embedding_model.embed(query)

results = store.search(
    query_vector=query_vector,
    limit=5,
)

print(f"Results found: {len(results)}")

for result in results:
    print("\n--- RESULT ---")
    print("Score:", result.score)
    print("Payload:", result.payload)