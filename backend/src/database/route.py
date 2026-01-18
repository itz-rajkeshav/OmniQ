from fastapi import APIRouter
from .mongoDBIngestor import MongoDBIngestor, ingest_mongodb
from .postgressIngestor import ingest_postgres_db , DatabaseIngestor

router = APIRouter()

@router.post("/upload-mongo")
async def upload_mongo(req:MongoDBIngestor):
    return ingest_mongodb(req)
    
@router.post("/upload-postgres")
async def upload_postgres(req:DatabaseIngestor):
    return ingest_postgres_db(req)