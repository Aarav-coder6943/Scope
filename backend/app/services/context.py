import json
from typing import Optional

from sqlalchemy.orm import Session

from app import models


def get_learning_context(db: Session, session_id: str) -> dict:
    context: dict = {
        "topic": None,
        "keywords": [],
        "concepts": [],
        "subtopics": [],
        "difficulty": "intermediate",
    }

    latest_textbook = (
        db.query(models.TextbookScan)
        .filter(models.TextbookScan.session_id == session_id)
        .order_by(models.TextbookScan.created_at.desc())
        .first()
    )
    if latest_textbook:
        context["topic"] = latest_textbook.topic
        context["difficulty"] = latest_textbook.difficulty or "intermediate"
        context["keywords"] = _parse_json_list(latest_textbook.keywords)
        context["concepts"] = _parse_json_list(latest_textbook.concepts)
        context["subtopics"] = _parse_json_list(latest_textbook.subtopics)

    return context


def _parse_json_list(value: Optional[str]) -> list:
    if not value:
        return []
    try:
        parsed = json.loads(value)
        return parsed if isinstance(parsed, list) else []
    except (json.JSONDecodeError, TypeError):
        return [v.strip() for v in value.split(",") if v.strip()]


def award_xp(db: Session, session_id: str, amount: int) -> int:
    session = db.query(models.UserSession).filter(models.UserSession.id == session_id).first()
    if session:
        session.xp = (session.xp or 0) + amount
        db.commit()
        return session.xp
    return 0


def check_and_award_achievement(
    db: Session, session_id: str, badge_name: str, badge_icon: str, description: str
):
    existing = (
        db.query(models.Achievement)
        .filter(
            models.Achievement.session_id == session_id,
            models.Achievement.badge_name == badge_name,
        )
        .first()
    )
    if not existing:
        achievement = models.Achievement(
            session_id=session_id,
            badge_name=badge_name,
            badge_icon=badge_icon,
            description=description,
        )
        db.add(achievement)
        db.commit()
