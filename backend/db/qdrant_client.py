from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
import os
from uuid import uuid4
from  connectDB import client

def check_collection(collection_name: str, vector_size: int = 384):
    try:
       
        collections = client.get_collections().collections
        collection_names = [col.name for col in collections]
        
        if collection_name not in collection_names:
            
            client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(
                    size=vector_size,
                    distance=Distance.COSINE
                )
            )
            return {
                "status":"success",
                "message":"collection created"
            }
        else:
            return {
                "status":"success",
                "message":"collection already exists"
            }
    except Exception as e:
        print(f"Error ensuring collection: {e}")
        raise e


def upsert_embeddings(user_id: str, file_id: str, chunks: list, embeddings: list):
  
    collection_name = user_id
    collection_info = check_collection(collection_name=collection_name, vector_size=384)
    
    if not collection_info:
        return{
            "status":"error",
            "message":"failed to load the collection"
        }
    
    try:
        if len(chunks) != len(embeddings):
            raise ValueError("mismatch in the chunks and embeddings")
        
        points = []
        for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            point_id = str(uuid4())
            
            point = PointStruct(
                id=point_id,
                vector=embedding,
                payload={
                    "user_id": user_id,
                    "file_id": file_id,
                    "chunk_index": idx,
                    "text": chunk,
                    "chunk_length": len(chunk)
                }
            )
            points.append(point)
        
        operation_info = client.upsert(
            collection_name=collection_name,
            points=points,
            wait=True
        )
        
        print(f"Upserted {len(points)} points to collection '{collection_name}'")
        
        return {
            "status": "success",
            "user_id": user_id,
            "collection": collection_name,
            "file_id": file_id,
            "points_upserted": len(points),
            "operation_id": operation_info.operation_id if hasattr(operation_info, 'operation_id') else None
        }
    
    except Exception as e:
        print(f"Error upserting embeddings: {e}")
        return {
            "status": "error",
            "message": str(e)
        }






