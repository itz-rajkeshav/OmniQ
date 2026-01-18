from fastapi import APIRouter, HTTPException, Body, Depends
from pydantic import BaseModel
from pathlib import Path
from .embedding import embed_document
from db.QDRANT.qdrant_client import check_collection, upsert_embeddings, search_similar , delete_user_file
from db.supabase.connectDB import get_db, engine
from db.supabase.crud.user_source_crud import upsert_user_source
from db.supabase.auth.auth import verify_user

router = APIRouter()


class EmbedRequest(BaseModel):
    file_id: str


class CollectionRequest(BaseModel):
    collection_name: str = "documents"
    vector_size: int = 384


class UpsertEmbeddingsRequest(BaseModel):
    user_id: str
    source_id: str
    file_title: str
    chunks: list
    embeddings: list
    source_type: str = "pdf"  

class SearchSimilarRequest(BaseModel):
    user_id: str
    user_query_vector: list
    limit: int = 4
    source_type: str = None 

class DeleteUserFileRequest(BaseModel):
    user_id: str
    source_title:str

@router.post("/embed/pdf")
async def embed_by_id(req: EmbedRequest, user = Depends(verify_user)):
    try:
        result = embed_document(req.file_id)
        return result
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/collection/create")
async def create_collection(
    req: CollectionRequest = Body(default=CollectionRequest())
):
    try:
        result = check_collection(
            collection_name=req.collection_name,
            vector_size=req.vector_size
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/embeddings/upsert")
async def upsert_embeddings_route(req: UpsertEmbeddingsRequest, user = Depends(verify_user)):
    try:
        # Upsert embeddings to Qdrant with transaction-like behavior
        result = upsert_embeddings(
            user_id=req.user_id,
            source_id=req.source_id,
            source_title=req.file_title,
            chunks=req.chunks,
            embeddings=req.embeddings,
            source_type=req.source_type 
        )
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
# not to call specifically it will be call by the pipeline 

@router.post("/search/similar")
async def searchSimilar(req: SearchSimilarRequest, user = Depends(verify_user)):
    try:
        result = search_similar(
            user_id=req.user_id,
            user_query_vector=req.user_query_vector,
            limit=req.limit,
            source_type=req.source_type
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/delete/source")
async def delete_source(req: DeleteUserFileRequest, user = Depends(verify_user)):
    try:
        result = delete_user_file(user_id=req.user_id, source_title=req.source_title)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

