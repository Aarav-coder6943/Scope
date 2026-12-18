import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models
from app.schemas import SessionCreate, SessionResponse, ProgressResponse, ContextResponse
from app.services.context import get_learning_context

router = APIRouter(prefix="/api/session", tags=["session"])


@router.post("", response_model=SessionResponse)
def create_session(data: SessionCreate, db: Session = Depends(get_db)):
    session_id = str(uuid.uuid4())
    session = models.UserSession(
        id=session_id,
        student_name=data.student_name,
        student_class=data.student_class,
        location=data.location,
        curriculum=data.curriculum,
        nickname=data.nickname,
        xp=0,
        streak=1,
        last_active=datetime.utcnow(),
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get("/{session_id}", response_model=SessionResponse)
def get_session(session_id: str, db: Session = Depends(get_db)):
    session = db.query(models.UserSession).filter(models.UserSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.get("/{session_id}/progress", response_model=ProgressResponse)
def get_progress(session_id: str, db: Session = Depends(get_db)):
    session = db.query(models.UserSession).filter(models.UserSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    concepts = db.query(models.TextbookScan).filter(
        models.TextbookScan.session_id == session_id
    ).count()
    missions_done = db.query(models.Mission).filter(
        models.Mission.session_id == session_id,
        models.Mission.status == "completed",
    ).count()
    achievements = db.query(models.Achievement).filter(
        models.Achievement.session_id == session_id
    ).all()

    recent = []
    for scan in (
        db.query(models.TextbookScan)
        .filter(models.TextbookScan.session_id == session_id)
        .order_by(models.TextbookScan.created_at.desc())
        .limit(3)
        .all()
    ):
        recent.append({"type": "textbook", "title": scan.topic, "date": str(scan.created_at)})

    return ProgressResponse(
        xp=session.xp or 0,
        streak=session.streak or 0,
        concepts_learned=concepts,
        missions_completed=missions_done,
        achievements=[
            {"name": a.badge_name, "icon": a.badge_icon, "description": a.description}
            for a in achievements
        ],
        recent_activity=recent,
    )


@router.get("/{session_id}/context", response_model=ContextResponse)
def get_context(session_id: str, db: Session = Depends(get_db)):
    ctx = get_learning_context(db, session_id)
    chat_count = db.query(models.ChatMessage).filter(
        models.ChatMessage.session_id == session_id
    ).count()
    return ContextResponse(
        current_topic=ctx.get("topic"),
        keywords=ctx.get("keywords", []),
        textbook_concepts=ctx.get("concepts", []),
        chat_history_count=chat_count,
    )
