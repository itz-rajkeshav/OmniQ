from sentence_transformers import SentenceTransformer
from typing import Dict, Any, List
import hashlib

model = SentenceTransformer("all-MiniLM-L6-v2")


def format_document_as_text(document: Dict[str, Any]) -> str:
    text_parts = []
    
    for key, value in document.items():
        if key == "_id":
            continue
        text_parts.append(f"{key}: {value}")
    
    return ", ".join(text_parts)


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


def embed_mongodb_documents(documents: List[Dict[str, Any]], mongo_url: str, database_name: str, collection_name: str) -> Dict[str, Any]:

    if not documents:
        raise ValueError("No documents provided for embedding")
    
    source_string = f"{mongo_url}_{database_name}_{collection_name}"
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
