from typing import Optional,Dict,List
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from .pipeline import rag_pipeline
from db.supabase.auth.auth import verify_user

router = APIRouter()


class RAGQueryRequest(BaseModel):
    query: str
    user_id: str
    top_k_search: int = 10
    top_k_rerank: int = 3
    max_tokens: int = 1000
    source_type: Optional[str] = None 


class RAGQueryResponse(BaseModel):
    status: str
    answer: str
    metadata: Optional[Dict] = None
    contexts: Optional[List] = None
    sources: Optional[List] = None
    message: Optional[str] = None
    error: Optional[str] = None



@router.post("/rag/query")
async def rag_query(req: RAGQueryRequest, user = Depends(verify_user)):
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    if not req.user_id.strip():
        raise HTTPException(status_code=400, detail="User ID cannot be empty")
    
    try:
        result = await rag_pipeline(
            query=req.query,
            user_id=req.user_id,
            top_k_search=req.top_k_search,
            top_k_rerank=req.top_k_rerank,
            max_tokens=req.max_tokens,
            source_type=req.source_type
        )
        
        return RAGQueryResponse(
            status=result["status"],
            answer=result.get("answer", ""),
            metadata=result.get("metadata"),
            contexts=result.get("contexts"),
            sources=result.get("sources"),
            message=result.get("message"),
            error=result.get("error")
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))