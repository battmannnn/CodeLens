from backend.embeddings.chunk_embeddings import ChunkEmbeddingGenerator
from backend.parser.chunk_builder import build_chunks


file_path = "data/test_repo/auth.py"

chunks = build_chunks(file_path)

generator = ChunkEmbeddingGenerator()

results = generator.generate(chunks)

print(f"Chunks embedded: {len(results)}")

for result in results:
    chunk = result["chunk"]
    vector = result["vector"]

    print("\n--- EMBEDDING ---")
    print("Entity:", chunk.entity_name)
    print("Type:", chunk.entity_type)
    print("Vector dimensions:", len(vector))
    print("First 5 values:", vector[:5])