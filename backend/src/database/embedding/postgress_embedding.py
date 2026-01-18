from pydantic import BaseModel
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer
from .mongodb_embedding import format_document_as_text
import hashlib

model = SentenceTransformer("all-MiniLM-L6-v2")

def embed_text(text: str) -> Dict[str, Any]:
    chunk_size = 500
    chunks = [
        text[i:i + chunk_size]
        for i in range(0, len(text), chunk_size)
    ]

    embeddings = model.encode(chunks)

    return {
        "chunks": chunks,
        "embeddings": embeddings.tolist(),
        "total_chunks": len(chunks)
    }


def embed_postgress_documents(documents: List[Dict[str, Any]], postgres_url: str, database_name: str) -> Dict[str, Any]:
    if not documents:
        raise ValueError("no documents provided for embedding")

    source_string = f"{postgres_url}_{database_name}"
    source_id = hashlib.sha256(source_string.encode()).hexdigest()[:12]
    all_text = []
    for doc in documents:
        doc_text = format_document_as_text(doc)
        all_text.append(doc_text)
    
    full_text = "\n\n".join(all_text)
    result = embed_text(full_text)
    return {
        **result,
        "source_id": source_id,
        "document_count": len(documents),
        "source_type": "database"
    }
