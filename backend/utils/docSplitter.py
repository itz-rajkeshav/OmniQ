from pathlib import Path
from uuid import uuid4

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

CHUNK_SIZE = 3 * 1024 * 1024

def split_and_save(file_bytes: bytes, filename: str, file_id: str = None, extension: str = "pdf"):
  
    file_size = len(file_bytes)

    if file_size <= CHUNK_SIZE:
        # Single file
        save_name = f"{file_id}.{extension}" if file_id else filename
        file_path = UPLOAD_DIR / save_name
        with file_path.open("wb") as f:
            f.write(file_bytes)
        return {"type": "single", "path": str(file_path), "file_id": file_id or save_name}
    
    else:
        # Chunked files
        folder_id = file_id or uuid4().hex
        folder_path = UPLOAD_DIR / folder_id
        folder_path.mkdir(exist_ok=True)

        num_chunks = 0
        for i in range(0, file_size, CHUNK_SIZE):
            chunk = file_bytes[i:i+CHUNK_SIZE]
            chunk_path = folder_path / f"chunk_{i//CHUNK_SIZE + 1}.{extension}"
            with chunk_path.open("wb") as f:
                f.write(chunk)
            num_chunks += 1

        return {"type": "chunks", "folder": str(folder_path), "chunks": num_chunks, "file_id": folder_id}