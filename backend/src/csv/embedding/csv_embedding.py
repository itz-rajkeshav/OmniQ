from sentence_transformers import SentenceTransformer
from pathlib import Path
import pandas as pd
from utils.docSplitter import UPLOAD_DIR

model = SentenceTransformer("all-MiniLM-L6-v2")


def embed_csv(csv_path: Path):
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    df = pd.read_csv(csv_path)
    
    text_rows = []
    for _, row in df.iterrows():
        row_text = ", ".join([f"{col}: {val}" for col, val in row.items()])
        text_rows.append(row_text)
    
    full_text = "\n".join(text_rows)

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
    csv_path = UPLOAD_DIR / f"{file_id}.csv"
    
    if csv_path.exists():
        result = embed_csv(csv_path)
        return {
            **result,
            "file_id": file_id,
            "storage_type": "single"
        }
    
    folder_path = UPLOAD_DIR / file_id
    if folder_path.exists() and folder_path.is_dir():
        chunk_files = sorted(
            folder_path.glob("chunk_*.csv"), 
            key=lambda x: int(x.stem.split('_')[1])
        )
        
        if not chunk_files:
            raise FileNotFoundError(f"No chunk files found for ID '{file_id}'")
        
        all_chunks = []
        all_embeddings = []
        
        for chunk_file in chunk_files:
            result = embed_csv(chunk_file)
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
    
    raise FileNotFoundError(f"CSV file with ID '{file_id}' not found")
