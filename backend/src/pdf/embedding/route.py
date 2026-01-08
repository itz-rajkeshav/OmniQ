from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from pathlib import Path
from .embedding import embed_document
from db.qdrant_client import check_collection, upsert_embeddings

router = APIRouter()


class EmbedRequest(BaseModel):
    file_id: str


class CollectionRequest(BaseModel):
    collection_name: str
    vector_size: int = 384


class UpsertEmbeddingsRequest(BaseModel):
    user_id: str
    file_id: str
    chunks: list
    embeddings: list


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
async def create_collection(req: CollectionRequest):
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
