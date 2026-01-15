from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLEnum
from datetime import datetime
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class UserSource(Base):
    __tablename__ = "user_sources"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String, nullable=False, index=True)
    source_id = Column(String, nullable=False, index=True)  # This is the file_id
    source_type = Column(
        SQLEnum("url", "document", "database", name="source_type_enum"),
        nullable=False
    )
    source_title=Column(String,nullable=False,index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<UserSource(user_id={self.user_id}, source_id={self.source_id}, type={self.source_type})>"
