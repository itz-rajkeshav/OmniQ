from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from db.supabase.auth.auth import verify_user
from db.supabase.connectDB import get_db_session
from .user_source_crud import get_user_sources as fetch_user_sources

router = APIRouter()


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