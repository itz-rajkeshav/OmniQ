from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from pathlib import Path
from uuid import uuid4
import hashlib
from utils.docSplitter import split_and_save
from db.supabase.auth.auth import verify_user

router = APIRouter()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload/pdf")
async def upload_pdf(file: UploadFile = File(...), user = Depends(verify_user)):
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    contents = await file.read()
    await file.close()
    
    file_id = hashlib.sha256(contents).hexdigest()[:6]
    
    for existing_file in UPLOAD_DIR.iterdir():
        if existing_file.is_file() and existing_file.suffix == ".pdf":
            existing_file.unlink()
        elif existing_file.is_dir():
            # Remove directory and all its contents (chunked files)
            for chunk_file in existing_file.iterdir():
                chunk_file.unlink()
            existing_file.rmdir()

    # Use utility function to save
    result = split_and_save(contents, file.filename, file_id)

    return {
        "message": "PDF uploaded successfully",
        "file_id": file_id,
        "filename": file.filename,
        "storage_info": result
    }
