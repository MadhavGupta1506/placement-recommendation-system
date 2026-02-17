from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance

# Use in-memory mode (no server needed)
# To use a server instead, replace with: QdrantClient(host="localhost", port=6333)
from qdrant_client import QdrantClient

client = QdrantClient(url="http://localhost:6333")


VECTOR_SIZE = 384

def create_collections():
    client.recreate_collection(
        collection_name="students",
        vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE)
    )

    client.recreate_collection(
        collection_name="jobs",
        vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE)
    )
