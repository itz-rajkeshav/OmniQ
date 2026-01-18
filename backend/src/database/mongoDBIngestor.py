from pymongo import MongoClient
from pydantic import BaseModel
from typing import List, Dict, Any
from db.QDRANT.qdrant_client import delete_user_file, get_source_id_by_title
from db.supabase.crud.user_source_crud import delete_user_source
from db.supabase.connectDB import get_db_session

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


def delete_mongo_source(user_id: str, source_title: str):
    delete_supabase_source(user_id, source_title)
    delete_qdrant_source(user_id, source_title)
    return {
        "status": "success",
        "message": "Source deleted successfully from both databases",
        "source_title": source_title
    }

def delete_qdrant_source(user_id: str, source_title: str):
    delete_user_file(user_id, source_title)
    return {
        "status": "success",
        "message": "Qdrant source deleted successfully"
    }

def delete_supabase_source(user_id: str, source_title: str):
    source_id = get_source_id_by_title(user_id, source_title)
    if not source_id:
        return {
            "status": "error",
            "message": "Source not found"
        }
    db = get_db_session()
    try:
        delete_user_source(db, user_id, source_id, source_title)
    finally:
        db.close()
    return {
        "status": "success",
        "message": "Supabase source deleted successfully"
    }