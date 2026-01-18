from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from .mongoDBIngestor import MongoDBIngestor, ingest_mongodb
from .postgressIngestor import ingest_postgres_db, DatabaseIngestor
from .embedding.mongodb_embedding import embed_mongodb_documents
from db.QDRANT.qdrant_client import upsert_embeddings

router = APIRouter()


class UpsertMongoEmbeddingsRequest(BaseModel):
    user_id: str
    mongo_url: str
    database_name: str
    collection_name: str
    limit: int = 1000


@router.post("/upload-mongo")
async def upload_mongo(req: MongoDBIngestor):
    try:
        documents = ingest_mongodb(req)
        return {
            "status": "success",
            "message": "MongoDB data ingested successfully",
            "document_count": len(documents),
            "documents": documents
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# direct call it for all mongo db stuff
@router.post("/embeddings/upsert-mongo")
async def upsert_mongo_embeddings(req: UpsertMongoEmbeddingsRequest):

    try:
        request = MongoDBIngestor(
            mongo_url=req.mongo_url,
            database_name=req.database_name,
            collection_name=req.collection_name,
            limit=req.limit
        )
        
        documents = ingest_mongodb(request)
        
        if not documents:
            raise HTTPException(
                status_code=400,
                detail="No documents found in the specified MongoDB collection"
            )
        
        embedding_result = embed_mongodb_documents(
            documents=documents,
            mongo_url=req.mongo_url,
            database_name=req.database_name,
            collection_name=req.collection_name
        )
        
        if not embedding_result.get("chunks") or not embedding_result.get("embeddings"):
            raise HTTPException(
                status_code=400,
                detail="Failed to generate embeddings from MongoDB documents"
            )
        
        chunks = embedding_result.get("chunks", [])
        embeddings = embedding_result.get("embeddings", [])
        source_id = embedding_result.get("source_id")
        
        source_title = f"{req.database_name}.{req.collection_name}"
        
        upsert_result = upsert_embeddings(
            user_id=req.user_id,
            source_id=source_id,
            source_title=source_title,
            chunks=chunks,
            embeddings=embeddings,
            source_type="database"
        )
        
        return {
            "status": "success",
            "message": "MongoDB data processed and uploaded successfully",
            "source_id": source_id,
            "source_title": source_title,
            "document_count": embedding_result.get("document_count"),
            "total_chunks": len(chunks),
            "upsert_result": upsert_result
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    
@router.post("/upload-postgres")
async def upload_postgres(req: DatabaseIngestor):
    return ingest_postgres_db(req)