from .connectDB import create_tables, engine
from .models.user_sourcemodel import Base
from sqlalchemy import inspect


def init_database():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print(f"\nTables in database: {tables}")


if __name__ == "__main__":
    init_database()
