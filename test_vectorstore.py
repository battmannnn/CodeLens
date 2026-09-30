from backend.vectorstore.qdrant_store import CodeVectorStore


store = CodeVectorStore()

print("Qdrant vector store initialized successfully.")
print("Collection:", store.collection_name)