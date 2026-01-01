from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from src.pdf.routes.route import router as pdf_router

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

app.include_router(pdf_router)

@app.get("/")
def home():
    return {"message": "Server started"}
