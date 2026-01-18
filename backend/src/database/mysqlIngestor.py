from pymysql import connect
from pydantic import BaseModel
from typing import List, Dict, Any
from db.QDRANT.qdrant_client import delete_user_file, get_source_id_by_title
from db.supabase.crud.user_source_crud import delete_user_source
from db.supabase.connectDB import get_db_session

class MySQLIngestor(BaseModel):
    mysql_url: str
    database_name: str
    table_name: str
    limit: int = 1000

def get_mysql_client(mysql_url: str):
    return connect(
        host=mysql_url.split(":")[0],
        user=mysql_url.split(":")[1],
        password=mysql_url.split(":")[2],
        database=mysql_url.split(":")[3],
        port=int(mysql_url.split(":")[4])
    )

def ingest_mysql_db(req: MySQLIngestor) -> List[Dict[str, Any]]:
    client = get_mysql_client(req.mysql_url)
    cursor = client.cursor()
    cursor.execute(f"SELECT * FROM {req.table_name} LIMIT {req.limit}")
    rows = cursor.fetchall()
    return rows

def delete_mysql_source(user_id: str, source_title: str):
    delete_supabase_source(user_id, source_title)
    delete_qdrant_source(user_id, source_title)
    return {
        "status": "success",
        "message": "Source deleted successfully from both databases",
        "source_title": source_title
    }

def delete_qdrant_source(user_id: str, source_title: str):
    delete_user_file(user_id, source_title)
    return {
        "status": "success",
        "message": "Qdrant source deleted successfully"
    }

def delete_supabase_source(user_id: str, source_title: str):
    source_id = get_source_id_by_title(user_id, source_title)
    if not source_id:
        return False
    db = get_db_session()
    try:
        delete_user_source(db, user_id, source_id, source_title)
    finally:
        db.close()
    return {
        "status": "success",
        "message": "Supabase source deleted successfully"
    }