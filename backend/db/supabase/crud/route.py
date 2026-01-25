from db.QDRANT.qdrant_client import delete_user_file
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from db.supabase.auth.auth import verify_user
from db.supabase.connectDB import get_db_session
from .user_source_crud import get_user_sources as fetch_user_sources
from pydantic import BaseModel
from .ai_usage_crud import (
    create_ai_usage as create_ai_usage_record, 
    get_ai_usage_last_days,
)
router = APIRouter()

class CreateAIUsageRequest(BaseModel):
    user_id: str
    usage_amount: int

class DeleteUserFileRequest(BaseModel):
    user_id: str
    source_title:str

def get_db():
    db = get_db_session()
    try:
        yield db
    finally:
        db.close()


@router.get("/user-sources")
async def get_user_sources_endpoint(
    user: dict = Depends(verify_user),
    db: Session = Depends(get_db)
):
    user_id = user.get("user_id")
    
    sources = fetch_user_sources(db, str(user_id))
    
    formatted_sources = []
    for source in sources:
        formatted_sources.append({
            "id": str(source.id),
            "type": source.source_type,
            "name": source.source_title,
            "status": "active", 
            "date": source.created_at.strftime("%b %d, %Y") if source.created_at else ""
        })
    
    return formatted_sources

@router.post("/delete/source")
async def delete_source(req: DeleteUserFileRequest, user: dict = Depends(verify_user)):
    try:
        print(f"Deleting source: {req.source_title}")
        result = delete_user_file(user_id=req.user_id, source_title=req.source_title)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/create/ai-usage")
async def create_ai_usage(req: CreateAIUsageRequest, user: dict = Depends(verify_user), db: Session = Depends(get_db)):
    try:
        create_ai_usage_record(db=db, user_id=req.user_id, usage_amount=req.usage_amount)
        return {
            "status": "success",
            "message": "AI usage created successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/get/ai-usage")
async def get_ai_usage_endpoint(days: int, user: dict = Depends(verify_user), db: Session = Depends(get_db)):
    try:
        user_id = user.get("user_id")
        ai_usage = get_ai_usage_last_days(db=db, user_id=str(user_id), days=days)
        
        usage_list = []
        for usage in ai_usage:
            usage_list.append({
                'id': usage.id,
                'user_id': usage.user_id,
                'usage_amount': usage.usage_amount,
                'created_at': usage.created_at.isoformat()
            })
        
        return {
            "status": "success",
            "message": "AI usage fetched successfully",
            "data": usage_list
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))