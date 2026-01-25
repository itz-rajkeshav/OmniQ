from sqlalchemy.orm import Session
from sqlalchemy import func, cast, Date
from ..models.model import AIUsage
from datetime import datetime, timedelta, timezone

def create_ai_usage(db: Session, user_id: str, usage_amount: int):
    ai_usage = AIUsage(
        user_id=user_id,
        usage_amount=usage_amount
    )
    db.add(ai_usage)
    db.commit()
    db.refresh(ai_usage)
    return ai_usage

def get_ai_usage_last_days(db: Session, user_id: str, days: int):
    since = datetime.now(timezone.utc) - timedelta(days=days)

    return (
        db.query(AIUsage)
        .filter(
            AIUsage.user_id == user_id,
            AIUsage.created_at >= since
        )
        .order_by(AIUsage.created_at.asc())
        .all()
    )