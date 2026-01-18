from requests import status_codes
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from .webscraping import scrape_website
from db.supabase.auth.auth import verify_user

router = APIRouter()

class ScrapeWebsiteRequest(BaseModel):
    url: str

# not to call it specifically it will be handle by the upsert embedding
@router.post("/scrape/website")
async def scrapeWebsite(req: ScrapeWebsiteRequest, user = Depends(verify_user)):
    try:
        result = scrape_website(req.url)
        return {
            "status": "success",
            "url": req.url,
            "title": result["title"],
            "text": result["text"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



