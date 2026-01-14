from sqlalchemy.orm import Session
from ..models.user_sourcemodel import UserSource
from datetime import datetime


def create_user_source(db: Session, user_id: str, source_id: str, source_type: str = "document"):
    user_source = UserSource(
        user_id=user_id,
        source_id=source_id,
        source_type=source_type
    )
    db.add(user_source)
    db.commit()
    db.refresh(user_source)
    return user_source


def get_user_source(db: Session, user_id: str, source_id: str):
    return db.query(UserSource).filter(
        UserSource.user_id == user_id,
        UserSource.source_id == source_id
    ).first()


def get_user_sources(db: Session, user_id: str):
    
    return db.query(UserSource).filter(UserSource.user_id == user_id).all()


def delete_user_source(db: Session, user_id: str, source_id: str):
    source = get_user_source(db, user_id, source_id)
    if source:
        db.delete(source)
        db.commit()
        return True
    return False


def upsert_user_source(db: Session, user_id: str, source_id: str, source_type: str = "document"):
    """
    Create or update a user source entry.
    If exists, updates the updated_at timestamp.
    If doesn't exist, creates a new entry.
    
    Returns:
        tuple: (UserSource, is_new)
    """
    existing = get_user_source(db, user_id, source_id)
    
    if existing:
        existing.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(existing)
        return existing, False
    else:
        new_source = create_user_source(db, user_id, source_id, source_type)
        return new_source, True
