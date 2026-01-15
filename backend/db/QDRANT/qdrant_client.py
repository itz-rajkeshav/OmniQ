from re import S
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue, MatchAny, PayloadSchemaType
from typing import Optional
from uuid import uuid4
from .connectDB import client
from db.supabase.connectDB import get_db
from db.supabase.crud import upsert_user_source, delete_user_source as delete_supabase_source, get_source_ids_by_type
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
                field_name="source_id",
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

def upsert_embeddings(user_id: str, source_id: str, source_title:str, chunks: list, embeddings: list, source_type: str = "pdf"):
    from db.supabase.connectDB import engine
    
    collection_info = check_collection(vector_size=384)
    
    if not collection_info:
        return{
            "status":"error",
            "message":"failed to load the collection"
        }
        
    file_exists = check_if_file_exists(user_id, source_id)
    
    if file_exists:
        # Get all points for this file
        scroll_result = client.scroll(
            collection_name=collection_name,
            scroll_filter=Filter(
                must=[
                    FieldCondition(
                        key="source_id",
                        match=MatchValue(value=source_id)
                    )
                ]
            ),
            limit=10000 
        )
        
        points = scroll_result[0] if scroll_result else []
        
        # If Supabase is configured, verify it can be updated before proceeding
        if engine is not None:
            try:
                with get_db() as db:
                    upsert_user_source(db, user_id, source_id, source_title, source_type)
            except Exception as e:
                return {
                    "status": "error",
                    "message": "file already exists but failed to update metadata",
                    "supabase_status": "failed",
                    "supabase_error": str(e)
                }
        
        return {
            "status": "success",
            "message": "file already exists",
            "user_id": user_id,
            "collection": collection_name,
            "source_id": source_id,
            "points_upserted": len(points),
            "file_replaced": False,
            "operation_id": None,
            "existing_points": len(points),
            "supabase_status": "updated" if engine is not None else "not_configured"
        }
    
    try:
        if len(chunks) != len(embeddings):
            raise ValueError("mismatch in the chunks and embeddings")
        
        # Step 1: Try Supabase first (if configured)
        supabase_user_source = None
        supabase_is_new = False
        
        if engine is not None:
            try:
                with get_db() as db:
                    supabase_user_source, supabase_is_new = upsert_user_source(db, user_id, source_id, source_title, source_type)
                    print(f"{'Created' if supabase_is_new else 'Updated'} user_source in Supabase: {supabase_user_source}")
            except Exception as supabase_error:
                # If Supabase fails, abort the entire operation
                print(f"Supabase upsert failed: {supabase_error}")
                return {
                    "status": "error",
                    "message": "Failed to upsert metadata to Supabase",
                    "supabase_status": "failed",
                    "supabase_error": str(supabase_error)
                }
        
        # Step 2: Now try Qdrant (only if Supabase succeeded or is not configured)
        points = []
        for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            point_id = str(uuid4())
            
            point = PointStruct(
                id=point_id,
                vector=embedding,
                payload={
                    "user_id": user_id,
                    "source_id": source_id,
                    "chunk_index": idx,
                    "text": chunk,
                    "chunk_length": len(chunk)
                }
            )
            points.append(point)
        
        try:
            operation_info = client.upsert(
                collection_name=collection_name,
                points=points,
                wait=True
            )
            
            print(f"Upserted {len(points)} points to collection '{collection_name}'")
            
            # Both operations succeeded
            return {
                "status": "success",
                "user_id": user_id,
                "collection": collection_name,
                "source_id": source_id,
                "points_upserted": len(points),
                "file_replaced": file_exists,
                "operation_id": operation_info.operation_id if hasattr(operation_info, 'operation_id') else None,
                "supabase_status": ("created" if supabase_is_new else "updated") if engine is not None else "not_configured",
                "supabase_record_id": supabase_user_source.id if supabase_user_source else None
            }
            
        except Exception as qdrant_error:
            # Qdrant failed, rollback Supabase if it was inserted
            print(f"Qdrant upsert failed: {qdrant_error}")
            
            if engine is not None and supabase_user_source:
                try:
                    with get_db() as db:
                        # Rollback: delete from Supabase if it was newly created
                        if supabase_is_new:
                            delete_supabase_source(db, user_id, source_id, source_title)
                            print(f"Rolled back Supabase record for user={user_id}, source={source_id}")
                except Exception as rollback_error:
                    print(f"Warning: Failed to rollback Supabase: {rollback_error}")
            
            return {
                "status": "error",
                "message": f"Failed to upsert embeddings to Qdrant: {str(qdrant_error)}",
                "qdrant_status": "failed",
                "qdrant_error": str(qdrant_error),
                "supabase_status": "rolled_back" if (engine is not None and supabase_is_new) else "not_affected"
            }
    
    except Exception as e:
        print(f"Error upserting embeddings: {e}")
        return {
            "status": "error",
            "message": str(e)
        }  

def search_similar(
    user_id: str,
    user_query_vector: list,
    limit: int = 4,
    source_type: Optional[str] = None,
):
    try:
        must_conditions = [
            FieldCondition(
                key="user_id",
                match=MatchValue(value=user_id)
            )
        ]

        if source_type:
            try:
                with get_db() as db:
                    source_ids = get_source_ids_by_type(db, user_id, source_type)
                    
                    if not source_ids:
                        return []
                    
                    must_conditions.append(
                        FieldCondition(
                            key="source_id",
                            match=MatchAny(any=source_ids)
                        )
                    )
            except Exception as e:
                print(f"Error fetching source_ids from Supabase: {e}")
                return {
                    "status": "error",
                    "message": f"Failed to fetch sources: {str(e)}"
                }

        query_result = client.query_points(
            collection_name=collection_name,
            query=user_query_vector,
            limit=limit,
            query_filter=Filter(must=must_conditions)
        )

        return [
            {
                "id": point.id,
                "score": point.score,
                "text": point.payload.get("text", ""),
                "source_id": point.payload.get("source_id", ""),
                "chunk_index": point.payload.get("chunk_index", 0)
            }
            for point in query_result.points
        ]

    except Exception as e:
        print(f"Error searching: {e}")
        return {
            "status": "error",
            "message": str(e)
        }
    
def check_if_file_exists(user_id: str, source_id: str):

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
                        key="source_id",
                        match=MatchValue(value=source_id)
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

    source_id = get_source_id_by_title(user_id, source_title)

    if not source_id:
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
                        key="source_id",
                        match=MatchValue(source_id)
                    ),
                ]
            )
        )
        
        try:
            with get_db() as db:
                deleted = delete_supabase_source(db, user_id, source_id, source_title)
                if deleted:
                    print(f"Deleted user_source from Supabase: user={user_id}, source={source_id}")
        except Exception as e:
            print(f"Warning: Qdrant delete succeeded but Supabase delete failed: {e}")
        
        return {
            "status": "success",
            "message": f"Deleted file {source_id} for user {user_id}"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

def get_source_id_by_title(user_id: str, source_title: str):
    try:
        with get_db() as db:
            result = (
                db.query(UserSource)
                .filter(
                    UserSource.user_id == user_id,
                    UserSource.source_title == source_title
                )
                .first()
            )
            return result.source_id if result else None
    except Exception as e:
        print(f"Error getting source_id by title: {e}")
        return None
