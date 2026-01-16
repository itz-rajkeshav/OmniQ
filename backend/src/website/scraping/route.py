from requests import status_codes
from fastapi import APIRouter,HTTPException
from pydantic import BaseModel
from .webscraping import scrape_website

router = APIRouter()

class ScrapeWebsiteRequest(BaseModel):
    url: str

@router.post("/scrape/website")
async def scrapeWebsite(req: ScrapeWebsiteRequest):
    try:
        result = scrape_website(req.url)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



