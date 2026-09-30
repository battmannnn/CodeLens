from backend.rag.context_builder import build_context
from backend.vectorstore.qdrant_store import CodeVectorStore
from backend.embeddings.embedding_model import CodeEmbeddingModel


store = CodeVectorStore()

embedding_model = CodeEmbeddingModel()

query = "How does the user authentication work?"

query_vector = embedding_model.embed(query)

results = store.search(
    query_vector=query_vector,
    limit=3,
)

context = build_context(results)

print("===== RETRIEVED CONTEXT =====")
print(context)