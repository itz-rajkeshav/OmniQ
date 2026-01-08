from qdrant_client import QdrantClient
import os

qdrant_url = os.getenv("Qdrant_APIURL", "http://localhost:6333")
qdrant_api_key = os.getenv("Qdrant_APIKEY")

# print(f"🔗 Connecting to Qdrant at: {qdrant_url}")
# print(f"🔑 API Key present: {'Yes' if qdrant_api_key else 'No'}")

client = QdrantClient(
    url=qdrant_url,
    api_key=qdrant_api_key,
)