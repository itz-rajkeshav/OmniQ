from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel
from pathlib import Path
from .embedding import embed_document
from db.QDRANT.qdrant_client import check_collection, upsert_embeddings, search_similar
from db.supabase.connectDB import get_db, engine
from db.supabase.crud.user_source_crud import upsert_user_source

router = APIRouter()


class EmbedRequest(BaseModel):
    file_id: str


class CollectionRequest(BaseModel):
    collection_name: str = "documents"
    vector_size: int = 384


class UpsertEmbeddingsRequest(BaseModel):
    user_id: str
    file_id: str
    file_title: str
    chunks: list
    embeddings: list

class SearchSimilarRequest(BaseModel):
    user_id:str
    user_query_vector:list


@router.post("/embed/pdf")
async def embed_by_id(req: EmbedRequest):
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
async def upsert_embeddings_route(req: UpsertEmbeddingsRequest):
    try:
        # Upsert embeddings to Qdrant
        result = upsert_embeddings(
            user_id=req.user_id,
            file_id=req.file_id,
            source_title=req.file_title,
            chunks=req.chunks,
            embeddings=req.embeddings
        )
        
        if engine is not None:
            try:
                with get_db() as db:
                    user_source, is_new = upsert_user_source(
                        db=db,
                        user_id=req.user_id,
                        source_id=req.file_id,
                        source_title=req.file_title,
                        source_type="document"
                    )
                    result["supabase_status"] = "created" if is_new else "updated"
                    result["supabase_record_id"] = user_source.id
            except Exception as db_error:
                result["supabase_status"] = "failed"
                result["supabase_error"] = str(db_error)
        else:
            result["supabase_status"] = "not_configured"
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
# not to call specifically it will be call by the pipeline 

@router.post("/search/similar")
async def searchSimilar(req:SearchSimilarRequest):
    try:
        result = search_similar(
            user_id=req.user_id,
            user_query_vector=req.user_query_vector
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500,detail=str(e))

