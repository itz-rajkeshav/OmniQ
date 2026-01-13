# note not to call specifically it will be call by the pipeline

from fastapi import APIRouter,HTTPException
from pydantic import BaseModel
from .embedding import embed_query

router = APIRouter()

class EmbedQuery(BaseModel):
    user_query:str

@router.post("/embed/userQuery")
async def embedQuery(req:EmbedQuery):
        result = embed_query(req.user_query)
        return result