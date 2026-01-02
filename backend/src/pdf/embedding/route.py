from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from pathlib import Path
from .embedding import embed_document

router = APIRouter()


class EmbedRequest(BaseModel):
    file_id: str


@router.post("/embed/pdf")
async def embed_by_id(req: EmbedRequest):
    try:
        # Let embed_document resolve the proper uploads directory (backend/uploads)
        result = embed_document(req.file_id)
        return result
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
