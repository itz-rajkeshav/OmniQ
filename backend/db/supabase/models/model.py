from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLEnum
from datetime import datetime, timezone
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String, nullable=False, index=True)
    name = Column(String, nullable=True)
    picture = Column(String, nullable=True)
    google_id = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class UserSource(Base):
    __tablename__ = "user_sources"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String, nullable=False, index=True)
    source_id = Column(String, nullable=False, index=True) 
    source_type = Column(
        SQLEnum("url", "pdf", "database", "csv", name="source_type_enum"),
        nullable=False
    )
    source_title=Column(String,nullable=False,index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<UserSource(user_id={self.user_id}, source_id={self.source_id}, type={self.source_type})>"

class AIUsage(Base):
    __tablename__ = "ai_usage"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String, nullable=False, index=True)
    usage_amount = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True),default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f"<AIUsage(user_id={self.user_id}, usage_amount={self.usage_amount}, created_at={self.created_at})>"