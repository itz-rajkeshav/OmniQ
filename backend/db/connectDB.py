from qdrant_client import QdrantClient
import os
client = QdrantClient(
    url=os.getenv("Quadrant_APIURL"),
    api_key=os.getenv("Quadrant_APIKEY")
)
print(client.get_collections())