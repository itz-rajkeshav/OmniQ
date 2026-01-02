from sentence_transformers import SentenceTransformer
from pathlib import Path
import fitz

model = SentenceTransformer("all-MiniLM-L6-v2")

def embed_pdf(pdf_path: Path):
    if not pdf_path.exists():
        raise FileNotFoundError("PDF not found")

    doc = fitz.open(pdf_path)
    pages = []
    for page in doc:
        pages.append(page.get_text())
    full_text = "".join(pages)

    chunk_size = 500
    chunks = [
        full_text[i:i + chunk_size]
        for i in range(0, len(full_text), chunk_size)
    ]

    embeddings = model.encode(chunks)

    return {
        "chunks": chunks,
        "embeddings": embeddings.tolist(),
        "total_chunks": len(chunks)
    }


def embed_document(file_id: str):
    # Resolve the uploads directory relative to backend folder
    uploads_dir = Path(__file__).parent.parent.parent.parent / "uploads"
    pdf_path = uploads_dir / f"{file_id}.pdf"
    
    # Check if it's a single file
    if pdf_path.exists():
        result = embed_pdf(pdf_path)
        result["file_id"] = file_id
        result["storage_type"] = "single"
        return result
    
    # Check if it's a chunked file (folder with chunks)
    folder_path = uploads_dir / file_id
    if folder_path.exists() and folder_path.is_dir():
        # Get all chunk files sorted by chunk number
        chunk_files = sorted(folder_path.glob("chunk_*.pdf"), 
                           key=lambda x: int(x.stem.split('_')[1]))
        
        if not chunk_files:
            raise FileNotFoundError(f"No chunk files found for ID '{file_id}'")
        
        # Combine all chunks and process
        all_chunks = []
        all_embeddings = []
        
        for chunk_file in chunk_files:
            result = embed_pdf(chunk_file)
            all_chunks.extend(result["chunks"])
            all_embeddings.extend(result["embeddings"])
        
        return {
            "file_id": file_id,
            "chunks": all_chunks,
            "embeddings": all_embeddings,
            "total_chunks": len(all_chunks),
            "storage_type": "chunked",
            "num_files": len(chunk_files)
        }
    
    raise FileNotFoundError(f"PDF file with ID '{file_id}' not found")