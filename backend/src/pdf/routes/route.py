from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
from uuid import uuid4
from src.utils.docSplitter import split_and_save
router = APIRouter()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload/pdf")
async def upload_pdf(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    contents = await file.read()
    await file.close()

    # remove first existing one 
    for existing_file in UPLOAD_DIR.iterdir():
        if existing_file.is_file() and existing_file.suffix == ".pdf":
            existing_file.unlink()

    result = split_and_save(contents, file.filename)

    return {
        "message": "PDF uploaded successfully",
        "result": result
    }
