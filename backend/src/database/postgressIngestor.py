from sqlalchemy import create_engine, text
from pydantic import BaseModel
from typing import List, Any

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
