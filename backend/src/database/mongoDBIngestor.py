from pymongo import MongoClient
from pydantic import BaseModel
from typing import List, Dict, Any

class MongoDBIngestor(BaseModel):
    mongo_url: str
    database_name: str
    collection_name: str
    limit: int = 1000


def get_mongo_client(mongo_url: str) -> MongoClient:
    return MongoClient(mongo_url)

def ingest_mongodb(req: MongoDBIngestor) -> List[Dict[str, Any]]:
    client = get_mongo_client(req.mongo_url)

    db = client[req.database_name]
    collection = db[req.collection_name]

    cursor = collection.find({}, limit=req.limit)

    documents = []
    for doc in cursor:
        doc["_id"] = str(doc["_id"])
        documents.append(doc)

    client.close()
    return documents
