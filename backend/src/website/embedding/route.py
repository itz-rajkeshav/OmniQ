from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from .embedding import embed_website
from db.QDRANT.qdrant_client import upsert_embeddings
from ..scraping.webscraping import scrape_website
from db.supabase.auth.auth import verify_user
import hashlib

router = APIRouter()

class EmbedWebsiteRequset(BaseModel):
    website_text: str

class UpsertEmbeddingsRequest(BaseModel):
    user_id: str
    url: str


# not to call this route directly, it will be called by upsert_embeddings_route
@router.post("/embed/website")
async def embedWebsite(req: EmbedWebsiteRequset):
    try:
        result = embed_website(req.website_text)
        return result
    except Exception as e:
        raise HTTPException(status_code = 500, detail = str(e))

@router.post("/embeddings/upsert")
async def upsert_embeddings_route(req: UpsertEmbeddingsRequest, user = Depends(verify_user)):
    try:
        source_id = hashlib.md5(req.url.encode()).hexdigest()
        
        try:
            scrape_result = scrape_website(req.url)
            website_text = scrape_result["text"]
            website_title = scrape_result["title"]
        except Exception as scrape_error:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to scrape website: {str(scrape_error)}"
            )
        
        embedding_result = embed_website(website_text)
        
        if embedding_result.get("status") == "error":
            raise HTTPException(
                status_code=400,
                detail=embedding_result.get("message", "Failed to embed website")
            )
        
        chunks = embedding_result.get("chunks", [])
        embeddings = embedding_result.get("embeddings", [])
        
        upsert_result = upsert_embeddings(
            user_id=req.user_id,
            source_id=source_id,
            source_title=website_title,
            chunks=chunks,
            embeddings=embeddings,
            source_type="url"
        )
        
        return {
            "status": "success",
            "message": "Website processed successfully",
            "url": req.url,
            "website_title": website_title,
            "source_id": source_id,
            "total_chunks": len(chunks),
            "upsert_result": upsert_result
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

