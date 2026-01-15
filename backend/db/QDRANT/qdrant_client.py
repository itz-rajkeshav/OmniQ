from re import S
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue, PayloadSchemaType
from uuid import uuid4
from .connectDB import client
from db.supabase.connectDB import get_db
from db.supabase.crud import upsert_user_source, delete_user_source as delete_supabase_source
from db.supabase.models.user_sourcemodel import UserSource
collection_name = "documents"

def check_collection(vector_size: int = 384 , collection_name:str = "documents" ):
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
            
            client.create_payload_index(
                collection_name=collection_name,
                field_name="user_id",
                field_schema=PayloadSchemaType.KEYWORD
            )
            client.create_payload_index(
                collection_name=collection_name,
                field_name="file_id",
                field_schema=PayloadSchemaType.KEYWORD
            )
            
            return {
                "status":"success",
                "message":"collection created"
            }
        return {
                "status":"success",
                "message":"collection already exists"
            }
    except Exception as e:
        return{
            "status":"error",
            "message":str(e)
        }

def upsert_embeddings(user_id: str, file_id: str, source_title:str, chunks: list, embeddings: list, source_type: str = "document"):
    collection_info = check_collection(vector_size=384)
    
    if not collection_info:
        return{
            "status":"error",
            "message":"failed to load the collection"
        }
        
    file_exists = check_if_file_exists(user_id, file_id)
    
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
        
        try:
            with get_db() as db:
                upsert_user_source(db, user_id, file_id, source_title, source_type)
        except Exception as e:
            print(f"Warning: Could not update Supabase: {e}")
        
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
        
        try:
            with get_db() as db:
                user_source, is_new = upsert_user_source(db, user_id, file_id, source_title, source_type)
                print(f"{'Created' if is_new else 'Updated'} user_source in Supabase: {user_source}")
        except Exception as e:
            print(f"Warning: Qdrant upsert succeeded but Supabase insert failed: {e}")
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

def search_similar(user_id: str, user_query_vector: list, limit: int = 4):
   
    try:
        query_result = client.query_points(
            collection_name=collection_name,
            query=user_query_vector,
            limit=limit,
            query_filter=Filter(
                must=[
                    FieldCondition(
                        key="user_id",
                        match=MatchValue(value=user_id)
                    )
                ]
            )
        )

        points = query_result.points 

        formatted_results = []
        for point in points:
            formatted_results.append({
                "id": point.id,
                "score": point.score,
                "text": point.payload.get("text", ""),
                "file_id": point.payload.get("file_id", ""),
                "chunk_index": point.payload.get("chunk_index", 0)
            })
        
        return formatted_results
    
    except Exception as e:
        print(f"Error searching: {e}")
        raise e
    
# def search_similar_by_specific_source(user_id:str,source_type:str)    
    
def check_if_file_exists(user_id: str, file_id: str):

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
                        key="user_id",
                        match=MatchValue(value = user_id)
                    ),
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

def delete_user_file(user_id: str, source_title:str):

    file_id = get_source_id_by_title(user_id,source_title)

    if not file_id:
        return {
            "status": "error",
            "message": "file not found"
        }

    try:
        client.delete(
            collection_name=collection_name,
            points_selector=Filter(
                must=[
                    FieldCondition(
                        key="user_id",
                        match=MatchValue(user_id)
                    ),
                    FieldCondition(
                        key="file_id",
                        match=MatchValue(file_id)
                    ),
                ]
            )
        )
        
        try:
            with get_db() as db:
                deleted = delete_supabase_source(db, user_id, file_id)
                if deleted:
                    print(f"Deleted user_source from Supabase: user={user_id}, file={file_id}")
        except Exception as e:
            print(f"Warning: Qdrant delete succeeded but Supabase delete failed: {e}")
        
        return {
            "status": "success",
            "message": f"Deleted file {file_id} for user {user_id}"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

def get_source_id_by_title(db, user_id: str, source_title: str):
    result = (
        db.query(UserSource)
        .filter(
            UserSource.user_id == user_id,
            UserSource.source_title == source_title
        )
        .first()
    )
    return result.file_id if result else None
