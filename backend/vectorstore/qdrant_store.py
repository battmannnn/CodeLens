from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
    FilterSelector,
)


class CodeVectorStore:

    def __init__(
        self,
        collection_name: str = "codelens_code",
        vector_size: int = 384,
    ):
        self.collection_name = collection_name
        self.client = QdrantClient(path=".qdrant")
        self._create_collection(vector_size)

    def _create_collection(self, vector_size: int):

        collections = self.client.get_collections().collections

        existing_names = [
            collection.name for collection in collections
        ]

        if self.collection_name not in existing_names:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=vector_size,
                    distance=Distance.COSINE,
                ),
            )

    def delete_repository(self, repo_id: str):
        """Delete all vectors belonging to a repository."""

        self.client.delete(
            collection_name=self.collection_name,
            points_selector=FilterSelector(
                filter=Filter(
                    must=[
                        FieldCondition(
                            key="repo_id",
                            match=MatchValue(value=repo_id),
                        )
                    ]
                )
            ),
        )

    def delete_file(self, repo_id: str, file_path: str):
        """Delete vectors belonging to one repository file."""

        self.client.delete(
            collection_name=self.collection_name,
            points_selector=FilterSelector(
                filter=Filter(
                    must=[
                        FieldCondition(
                            key="repo_id",
                            match=MatchValue(value=repo_id),
                        ),
                        FieldCondition(
                            key="file",
                            match=MatchValue(value=file_path),
                        ),
                    ]
                )
            ),
        )

    def add_vector(self, vector, payload, point_id):

        self.client.upsert(
            collection_name=self.collection_name,
            points=[
                PointStruct(
                    id=point_id,
                    vector=vector,
                    payload=payload,
                )
            ],
        )

    def search(
        self,
        query_vector,
        limit=5,
        repo_id=None,
    ):
        """Search for relevant code chunks."""

        query_filter = None

        if repo_id:
            query_filter = Filter(
                must=[
                    FieldCondition(
                        key="repo_id",
                        match=MatchValue(value=repo_id),
                    )
                ]
            )

        results = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            query_filter=query_filter,
            limit=limit,
        )

        return results.points

    def count_repository(self, repo_id: str) -> int:
        """Return total indexed chunks for a repository."""

        result = self.client.count(
            collection_name=self.collection_name,
            count_filter=Filter(
                must=[
                    FieldCondition(
                        key="repo_id",
                        match=MatchValue(value=repo_id),
                    )
                ]
            ),
            exact=True,
        )

        return result.count
