from fastapi import APIRouter, HTTPException , Body
from pydantic import BaseModel
from pathlib import Path
from .embedding import embed_document
from db.QDRANT.qdrant_client import check_collection, upsert_embeddings , search_similar

router = APIRouter()


class EmbedRequest(BaseModel):
    file_id: str


class CollectionRequest(BaseModel):
    collection_name: str = "documents"
    vector_size: int = 384


class UpsertEmbeddingsRequest(BaseModel):
    user_id: str
    file_id: str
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
        result = upsert_embeddings(
            user_id=req.user_id,
            file_id=req.file_id,
            chunks=req.chunks,
            embeddings=req.embeddings
        )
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

