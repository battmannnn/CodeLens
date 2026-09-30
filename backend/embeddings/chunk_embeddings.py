from backend.embeddings.embedding_model import CodeEmbeddingModel
from backend.parser.chunks import CodeChunk


class ChunkEmbeddingGenerator:

    def __init__(self):
        self.model = CodeEmbeddingModel()

    def generate(self, chunks: list[CodeChunk]) -> list[dict]:
        results = []

        for chunk in chunks:
            vector = self.model.embed(chunk.content)

            results.append({
                "vector": vector,
                "chunk": chunk,
            })

        return results