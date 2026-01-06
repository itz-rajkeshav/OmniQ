from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
import os
from uuid import uuid4
from  connectDB import client

# here we give the collection name as the user id 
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
        
    file_exists = check_if_file_exists(collection_name, file_id)
    
    if file_exists:
        # Get all points for this file
        scroll_result = client.scroll(
            collection_name=collection_name,
            scroll_filter=Filter(
                must=[
                    FieldCondition(
                        key="file_id",
                        match=MatchValue(value=file_id)
                    )
                ]
            ),
            limit=10000 
        )
        
        points = scroll_result[0] if scroll_result else []
        
        return {
            "status": "success",
            "message": "file already exists",
            "user_id": user_id,
            "collection": collection_name,
            "file_id": file_id,
            "points_upserted": len(points),
            "file_replaced": False,
            "operation_id": None,
            "existing_points": len(points)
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
            "file_replaced": file_exists,
            "operation_id": operation_info.operation_id if hasattr(operation_info, 'operation_id') else None
        }
    
    except Exception as e:
        print(f"Error upserting embeddings: {e}")
        return {
            "status": "error",
            "message": str(e)
        }  

def search_similar(collection_name: str, user_query_vector: list, limit: int = 4):
   
    try:
        
        results = client.search(
            collection_name=collection_name,
            user_query_vector=user_query_vector,
            limit=limit,
        )

        formatted_results = []
        for result in results:
            formatted_results.append({
                "id": result.id,
                "score": result.score,
                "text": result.payload.get("text", ""),
                "file_id": result.payload.get("file_id", ""),
                "chunk_index": result.payload.get("chunk_index", 0)
            })
        
        return formatted_results
    
    except Exception as e:
        print(f"Error searching: {e}")
        raise e
    
def check_if_file_exists(collection_name: str, file_id: str):

    try:
        collections = client.get_collections().collections
        collection_names = [col.name for col in collections]
        
        if collection_name not in collection_names:
            return False
        
        results = client.scroll(
            collection_name=collection_name,
            scroll_filter=Filter(
                must=[
                    FieldCondition(
                        key="file_id",
                        match=MatchValue(value=file_id)
                    )
                ]
            ),
            limit=1
        )
        
        return len(results[0]) > 0
    
    except Exception as e:
        print(f"Error checking file existence: {e}")
        return False
