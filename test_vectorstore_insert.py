from backend.embeddings.chunk_embeddings import ChunkEmbeddingGenerator
from backend.parser.chunk_builder import build_chunks
from backend.vectorstore.qdrant_store import CodeVectorStore


file_path = "data/test_repo/auth.py"

chunks = build_chunks(file_path)

generator = ChunkEmbeddingGenerator()
embedded_chunks = generator.generate(chunks)

store = CodeVectorStore()

for index, item in enumerate(embedded_chunks):

    chunk = item["chunk"]
    vector = item["vector"]

    payload = {
        "file": chunk.file,
        "entity_type": chunk.entity_type,
        "entity_name": chunk.entity_name,
        "language": chunk.language,
        "start_line": chunk.start_line,
        "end_line": chunk.end_line,
        "content": chunk.content,
    }

    store.add_vector(
        vector=vector,
        payload=payload,
        point_id=index + 1,
    )

print(f"Inserted {len(embedded_chunks)} code chunks into Qdrant.")