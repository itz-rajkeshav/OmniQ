from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from src.pdf.pdfSave.route import router as pdf_router
from src.pdf.embedding.route import router as embedding_router
from db.QDRANT.connectDB import client
from src.userQuery.route import router as QueryEmbedding_router
from src.rag.route import router as rag_router
from src.website.scraping.route import router as website_scraping_router
from db.supabase.init_db import init_database
from src.website.embedding.route import router as website_embedding_router
from src.csv.route import router as csv_router
from src.database.route import router as database_router
from db.supabase.auth.route import router as auth_router
from db.supabase.crud.route import router as crud_router



init_database()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# logger middleware
@app.middleware("http")
async def custom_middleware(request: Request, call_next):
    print("➡️ Request URL:", request.url)
    response = await call_next(request)
    return response

app.include_router(auth_router)
app.include_router(crud_router)
app.include_router(pdf_router, prefix="/pdf")
app.include_router(embedding_router, prefix="/pdf")
app.include_router(QueryEmbedding_router)
app.include_router(rag_router)
app.include_router(website_scraping_router)
app.include_router(website_embedding_router, prefix="/website")
app.include_router(csv_router, prefix="/csv")
app.include_router(database_router, prefix="/database")
@app.get("/")
def home():
    return {"message": "Server started"}

@app.get("/collections")
def get_collections():
    return client.get_collections()
