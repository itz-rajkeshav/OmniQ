from qdrant_client import QdrantClient
import os
client = QdrantClient(
    url=os.getenv("Quadrant_APIURL", "http://localhost:6333"),
    api_key=os.getenv("Quadrant_APIKEY"),
)