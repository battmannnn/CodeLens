from backend.embeddings.embedding_model import CodeEmbeddingModel
from backend.vectorstore.qdrant_store import CodeVectorStore


class VectorRetriever:
    """
    Semantic vector retriever for CodeLens.

    Converts a user question into an embedding
    and retrieves the most relevant code chunks
    from Qdrant.
    """

    def __init__(
        self,
        top_k: int = 5,
    ):
        self.top_k = top_k

        self.embedding_model = (
            CodeEmbeddingModel()
        )

        self.vector_store = (
            CodeVectorStore()
        )

    def retrieve(
        self,
        question: str,
        repo_id: str,
    ) -> list[dict]:
        """
        Retrieve the most relevant code chunks
        for a question from a specific repository.
        """

        if not question.strip():
            return []

        if not repo_id:
            raise ValueError(
                "repo_id is required for retrieval."
            )

        # -------------------------------------------------
        # 1. Convert question into embedding
        # -------------------------------------------------

        query_vector = (
            self.embedding_model.embed(
                question
            )
        )

        # -------------------------------------------------
        # 2. Search Qdrant
        # -------------------------------------------------

        results = self.vector_store.search(
            query_vector=query_vector,
            limit=self.top_k,
            repo_id=repo_id,
        )

        # -------------------------------------------------
        # 3. Convert Qdrant results into dictionaries
        # -------------------------------------------------

        retrieved_chunks = []

        for result in results:

            payload = result.payload or {}

            retrieved_chunks.append(
                {
                    "score": result.score,
                    "content": payload.get(
                        "content",
                        "",
                    ),
                    "file": payload.get(
                        "file",
                        "",
                    ),
                    "language": payload.get(
                        "language",
                        "",
                    ),
                    "entity_type": payload.get(
                        "entity_type",
                        "",
                    ),
                    "entity_name": payload.get(
                        "entity_name",
                        "",
                    ),
                    "start_line": payload.get(
                        "start_line",
                        0,
                    ),
                    "end_line": payload.get(
                        "end_line",
                        0,
                    ),
                    "repo_id": payload.get(
                        "repo_id",
                        repo_id,
                    ),
                }
            )

        return retrieved_chunks