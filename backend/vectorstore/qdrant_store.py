from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams,PointStruct


class CodeVectorStore:

    def __init__(
        self,
        collection_name: str = "codelens_code",
        vector_size: int = 384,
    ):
        self.collection_name = collection_name

        self.client = QdrantClient(
            path=".qdrant"
        )

        self._create_collection(vector_size)

    def _create_collection(self, vector_size: int):
        collections = self.client.get_collections().collections

        existing_names = [collection.name for collection in collections]

        if self.collection_name not in existing_names:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=vector_size,
                    distance=Distance.COSINE,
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
    def search(self, query_vector, limit=5):
     results = self.client.query_points(
        collection_name=self.collection_name,
        query=query_vector,
        limit=limit,
    )

     return results.points