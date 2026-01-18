from sqlalchemy import create_engine, text
from pydantic import BaseModel
from typing import List, Any
from db.QDRANT.qdrant_client import delete_user_file, get_source_id_by_title
from db.supabase.crud.user_source_crud import delete_user_source
from db.supabase.connectDB import get_db_session

class DatabaseIngestor(BaseModel):
    database_name: str
    database_username: str
    database_password: str
    database_host: str
    database_port: int
    table_name: str
    limit: int = 1000  


def get_engine(req: DatabaseIngestor):
    database_url = (
        f"postgresql+psycopg2://{req.database_username}:"
        f"{req.database_password}@"
        f"{req.database_host}:"
        f"{req.database_port}/"
        f"{req.database_name}"
    )
    return create_engine(database_url)


def ingest_postgres_db(req: DatabaseIngestor) -> List[Any]:
    engine = get_engine(req)

    query = text(f'''
        SELECT *
        FROM "{req.table_name}"
        LIMIT :limit
    ''')

    with engine.connect() as conn:
        result = conn.execute(query, {"limit": req.limit})
        rows = result.fetchall()
        # Convert SQLAlchemy Row objects to dictionaries for JSON serialization
        rows_as_dicts = [dict(row._mapping) for row in rows]

    return rows_as_dicts


def delete_postgres_source(user_id: str, source_title: str):
    delete_supabase_source(user_id, source_title)
    delete_qdrant_source(user_id, source_title)
    return {
        "status": "success",
        "message": "Source deleted successfully from both databases",
        "source_title": source_title
    }

def delete_supabase_source(user_id: str, source_title: str):
    source_id = get_source_id_by_title(user_id, source_title)
    if not source_id:
        return {
            "status": "error",
            "message": "Source not found"
        }
    db = get_db_session()
    try:
        delete_user_source(db, user_id, source_id, source_title)
    finally:
        db.close()
    return {
        "status": "success",
        "message": "Supabase source deleted successfully"
    }

def delete_qdrant_source(user_id: str, source_title: str):
    delete_user_file(user_id, source_title)
    return {
        "status": "success",
        "message": "Qdrant source deleted successfully"
    }