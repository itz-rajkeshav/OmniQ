from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from .mongoDBIngestor import MongoDBIngestor, ingest_mongodb, delete_mongo_source
from .postgressIngestor import ingest_postgres_db, DatabaseIngestor, delete_postgres_source
from .embedding.mongodb_embedding import embed_mongodb_documents
from .embedding.postgress_embedding import embed_postgress_documents
from db.QDRANT.qdrant_client import upsert_embeddings
from db.supabase.auth.auth import verify_user
from .mysqlIngestor import  delete_mysql_source, MySQLIngestor, ingest_mysql_db
from .embedding.mysql_embedding import embed_mysql_documents
router = APIRouter()


class UpsertMongoEmbeddingsRequest(BaseModel):
    user_id: str
    mongo_url: str
    database_name: str
    collection_name: str
    limit: int = 1000
    
class UpsertPostgresEmbeddingsRequest(BaseModel):
    user_id: str
    database_username: str
    database_password: str
    database_host: str
    database_port: int
    database_name: str
    table_name: str
    limit: int = 1000

class UpsertMySQLEmbeddingsRequest(BaseModel):
    user_id: str
    mysql_url: str
    database_name: str
    table_name: str
    limit: int = 1000

class DeletePostgresEmbeddingsRequest(BaseModel):
    user_id: str
    source_title:str

class DeleteMongoEmbeddingsRequest(BaseModel):
    user_id: str
    source_title:str

class DeleteMySQLEmbeddingsRequest(BaseModel):
    user_id: str
    source_title:str


@router.post("/upload-mongo")
async def upload_mongo(req: MongoDBIngestor, user = Depends(verify_user)):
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
async def upsert_mongo_embeddings(req: UpsertMongoEmbeddingsRequest, user = Depends(verify_user)):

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
async def upload_postgres(req: DatabaseIngestor, user = Depends(verify_user)):
    return ingest_postgres_db(req)

@router.post("/embeddings/upsert-postgres")
async def upsert_postgres_embeddings(req: UpsertPostgresEmbeddingsRequest, user = Depends(verify_user)):
    try:
        request = DatabaseIngestor(
            database_name=req.database_name,
            database_username=req.database_username,
            database_password=req.database_password,
            database_host=req.database_host,
            database_port=req.database_port,
            table_name=req.table_name,
            limit=req.limit
        )
        documents = ingest_postgres_db(request)
        if not documents:
            raise HTTPException(
                status_code=400,
                detail="No documents found in the specified PostgreSQL table"
            )
        embedding_result = embed_postgress_documents(documents=documents, postgres_url= request,  database_name=req.database_name)
        if not embedding_result.get("chunks") or not embedding_result.get("embeddings"):
            raise HTTPException(
                status_code=400,
                detail="Failed to generate embeddings from PostgreSQL documents"
            )
        chunks = embedding_result.get("chunks", [])
        embeddings = embedding_result.get("embeddings", [])
        source_id = embedding_result.get("source_id")
        source_title = f"{req.database_name}.{req.table_name}"
        upsert_result = upsert_embeddings(user_id=req.user_id, source_id=source_id, source_title=source_title, chunks=chunks, embeddings=embeddings, source_type="database")
        return {
            "status": "success",
            "message": "PostgreSQL data processed and uploaded successfully",
            "source_id": source_id,
            "source_title": source_title,
            "document_count": embedding_result.get("document_count"),
            "total_chunks": len(chunks),
            "upsert_result": upsert_result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/embeddings/upsert-mysql")
async def upsert_mysql_embeddings(req: UpsertMySQLEmbeddingsRequest, user = Depends(verify_user)):
    try:
        request = MySQLIngestor(
            mysql_url=req.mysql_url,
            database_name=req.database_name,
            table_name=req.table_name,
            limit=req.limit
        )
        documents = ingest_mysql_db(request)
        if not documents:
            raise HTTPException(
                status_code=400,
                detail="No documents found in the specified MySQL table"
            )
        embedding_result = embed_mysql_documents(documents=documents, mysql_url=request.mysql_url, database_name=request.database_name)
        if not embedding_result.get("chunks") or not embedding_result.get("embeddings"):
            raise HTTPException(
                status_code=400,
                detail="Failed to generate embeddings from MySQL documents"
            )
        chunks = embedding_result.get("chunks", [])
        embeddings = embedding_result.get("embeddings", [])
        source_id = embedding_result.get("source_id")
        source_title = f"{req.database_name}.{req.table_name}"
        upsert_result = upsert_embeddings(user_id=req.user_id, source_id=source_id, source_title=source_title, chunks=chunks, embeddings=embeddings, source_type="database")
        return {
            "status": "success",
            "message": "MySQL data processed and uploaded successfully",
            "source_id": source_id,
            "source_title": source_title,
            "document_count": embedding_result.get("document_count"),
            "total_chunks": len(chunks),
            "upsert_result": upsert_result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/delete/postgres")
async def delete_postgres_embeddings(req: DeletePostgresEmbeddingsRequest, user = Depends(verify_user)):
    return delete_postgres_source(user_id=req.user_id, source_title=req.source_title)

@router.delete("/delete/mongo")
async def delete_mongo_embeddings(req: DeleteMongoEmbeddingsRequest, user = Depends(verify_user)):
    return delete_mongo_source(user_id=req.user_id, source_title=req.source_title)

@router.delete("/delete/mysql")
async def delete_mysql_embeddings(req: DeleteMySQLEmbeddingsRequest, user = Depends(verify_user)):
    return delete_mysql_source(user_id=req.user_id, source_title=req.source_title)
