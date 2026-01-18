from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from pydantic import BaseModel
from pathlib import Path
import hashlib
import json
from .embedding.csv_embedding import embed_document
from db.QDRANT.qdrant_client import upsert_embeddings
from utils.docSplitter import UPLOAD_DIR, split_and_save
from db.supabase.auth.auth import verify_user

router = APIRouter()


class EmbedRequest(BaseModel):
    file_id: str

class UpsertEmbeddingsRequest(BaseModel):
    user_id: str
    file_id: str

def _clean_old_csv_files():
    for existing_file in UPLOAD_DIR.iterdir():
        if existing_file.is_file():

            if existing_file.suffix == ".csv":
                existing_file.unlink()

            elif existing_file.name.endswith("_metadata.json"):
                existing_file.unlink()
        elif existing_file.is_dir():
            for chunk_file in existing_file.iterdir():
                if chunk_file.suffix == ".csv":
                    chunk_file.unlink()
            if not list(existing_file.iterdir()): 
                existing_file.rmdir()


async def _process_csv_upload(file: UploadFile):
    """Process and save uploaded CSV file"""
    if not file.filename.endswith('.csv'):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are allowed"
        )

    contents = await file.read()
    await file.close()
    
    file_id = hashlib.sha256(contents).hexdigest()[:6]
    
    _clean_old_csv_files()
    
    result = split_and_save(contents, file.filename, file_id, extension="csv")
    
    # Save metadata with original filename
    metadata = {
        "file_id": file_id,
        "original_filename": file.filename
    }
    metadata_path = UPLOAD_DIR / f"{file_id}_metadata.json"
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f)
    
    return {
        "file_id": file_id,
        "filename": file.filename,
        "storage_info": result
    }


def _get_original_filename(file_id: str) -> str:

    metadata_path = UPLOAD_DIR / f"{file_id}_metadata.json"
    
    if metadata_path.exists():
        with open(metadata_path, 'r') as f:
            metadata = json.load(f)
            return metadata.get("original_filename", f"csv_{file_id}")
    
    return f"csv_{file_id}"


@router.post("/upload/csv")
async def upload_csv(file: UploadFile = File(...), user = Depends(verify_user)):
    upload_result = await _process_csv_upload(file)
    
    return {
        "message": "CSV uploaded successfully",
        **upload_result
    }


@router.post("/embed/csv")
async def embed_csv(file: UploadFile = File(...), user = Depends(verify_user)):
    try:
        upload_result = await _process_csv_upload(file)
        
        embedding_result = embed_document(upload_result["file_id"])
        
        return {
            "status": "success",
            "message": "CSV uploaded and embedded successfully",
            "file_id": upload_result["file_id"],
            "filename": upload_result["filename"],
            "storage_info": upload_result["storage_info"],
            "chunks": embedding_result.get("chunks"),
            "embeddings": embedding_result.get("embeddings"),
            "total_chunks": embedding_result.get("total_chunks"),
            "storage_type": embedding_result.get("storage_type", "single")
        }
        
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/embeddings/upsert")
async def upsert_embeddings_route(req: UpsertEmbeddingsRequest, user = Depends(verify_user)):
    try:
        embedding_result = embed_document(req.file_id)
        
        if not embedding_result.get("chunks") or not embedding_result.get("embeddings"):
            raise HTTPException(
                status_code=400,
                detail="Failed to generate embeddings from CSV file"
            )
        
        chunks = embedding_result.get("chunks", [])
        embeddings = embedding_result.get("embeddings", [])
        file_id = embedding_result.get("file_id", req.file_id)
        
        # Get original filename from metadata
        csv_title = _get_original_filename(req.file_id)
        
        # Verify file exists
        csv_path = UPLOAD_DIR / f"{req.file_id}.csv"
        folder_path = UPLOAD_DIR / req.file_id
        if not csv_path.exists() and not folder_path.exists():
            raise HTTPException(status_code=404, detail="CSV file not found")
        
        upsert_result = upsert_embeddings(
            user_id=req.user_id,
            source_id=file_id,
            source_title=csv_title,
            chunks=chunks,
            embeddings=embeddings,
            source_type="csv"
        )
        
        return {
            "status": "success",
            "message": "CSV processed and uploaded successfully",
            "file_id": file_id,
            "csv_title": csv_title,
            "total_chunks": len(chunks),
            "storage_type": embedding_result.get("storage_type", "single"),
            "upsert_result": upsert_result
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
