import json
from datetime import datetime

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app import models
from app.schemas import MissionGenerateRequest, MissionResponse
from app.services import ai
from app.services.context import get_learning_context, award_xp, check_and_award_achievement
from app.services.errors import ai_http_error
from app.services.normalize import as_str, as_int, as_bool
from app.config import settings

router = APIRouter(prefix="/api/missions", tags=["missions"])

MAX_XP_PER_MISSION = 200


@router.post("/generate", response_model=MissionResponse)
async def generate_mission(data: MissionGenerateRequest, db: Session = Depends(get_db)):
    if not settings.any_ai_configured:
        raise HTTPException(status_code=500, detail="AI is not configured. Set GEMINI_API_KEY or GROQ_API_KEY in the server environment.")

    session = db.query(models.UserSession).filter(models.UserSession.id == data.session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    ctx = get_learning_context(db, data.session_id)
    concept = data.concept or ctx.get("topic") or "General Science"
    difficulty = ctx.get("difficulty", "intermediate")

    try:
        result = await ai.generate_mission(concept, difficulty)
    except Exception as e:  # noqa: BLE001
        raise ai_http_error(e, "Mission generation failed")

    title = as_str(result.get("title"), "Science Mission")[:150]
    description = as_str(result.get("description"))
    if not description:
        raise HTTPException(status_code=502, detail="Could not create a mission. Please try again.")
    xp_reward = as_int(result.get("xp_reward"), default=50, lo=10, hi=MAX_XP_PER_MISSION)

    mission = models.Mission(
        session_id=data.session_id,
        title=title,
        description=description,
        concept=as_str(result.get("concept"), concept)[:150],
        status="active",
        xp_reward=xp_reward,
    )
    db.add(mission)
    db.commit()
    db.refresh(mission)

    return MissionResponse(
        id=mission.id,
        title=mission.title,
        description=mission.description,
        concept=mission.concept,
        status=mission.status,
        xp_reward=mission.xp_reward,
    )


@router.get("/{session_id}")
def list_missions(session_id: str, db: Session = Depends(get_db)):
    missions = (
        db.query(models.Mission)
        .filter(models.Mission.session_id == session_id)
        .order_by(models.Mission.created_at.desc())
        .limit(30)
        .all()
    )
    return [
        {
            "id": m.id,
            "title": m.title,
            "description": m.description,
            "concept": m.concept,
            "status": m.status,
            "xp_reward": m.xp_reward,
            "evaluation": m.evaluation,
            "created_at": str(m.created_at),
            "completed_at": str(m.completed_at) if m.completed_at else None,
        }
        for m in missions
    ]


@router.post("/evaluate")
async def evaluate_mission(
    session_id: str = Form(...),
    mission_id: int = Form(...),
    notes: str = Form(""),
    file: UploadFile = File(None),
    db: Session = Depends(get_db),
):
    if not settings.any_ai_configured:
        raise HTTPException(status_code=500, detail="AI is not configured. Set GEMINI_API_KEY or GROQ_API_KEY in the server environment.")

    mission = db.query(models.Mission).filter(
        models.Mission.id == mission_id,
        models.Mission.session_id == session_id,
    ).first()
    if not mission:
        raise HTTPException(status_code=404, detail="Mission not found")
    if mission.status == "completed":
        raise HTTPException(status_code=409, detail="Mission already completed")

    notes = (notes or "").strip()[:4000]
    image_bytes = None
    mime = "image/jpeg"
    if file and file.filename:
        image_bytes = await file.read()
        if len(image_bytes) > 15 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="File too large (max 15 MB)")
        mime = file.content_type or "image/jpeg"
    if not notes and not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="Add what you discovered (notes or a photo) so the mission can be evaluated",
        )

    try:
        result = await ai.evaluate_mission(
            mission.title,
            mission.description,
            mission.concept,
            notes,
            image_bytes,
            mime,
        )
    except Exception as e:  # noqa: BLE001
        raise ai_http_error(e, "Evaluation failed")

    passed = as_bool(result.get("passed"), default=True)
    feedback = as_str(result.get("feedback"), "Mission reviewed.")
    # Never trust the model with XP amounts: clamp to the mission's own reward.
    xp_earned = as_int(result.get("xp_earned"), default=mission.xp_reward, lo=0, hi=mission.xp_reward)
    badge = as_str(result.get("badge")) or None

    if passed:
        mission.status = "completed"
        mission.completed_at = datetime.utcnow()
        mission.evaluation = json.dumps({"passed": passed, "feedback": feedback, "badge": badge})
        award_xp(db, session_id, xp_earned)
        check_and_award_achievement(
            db, session_id, "Mission Complete", "🎯", "Completed your first mission"
        )
    else:
        mission.evaluation = json.dumps({"passed": passed, "feedback": feedback, "badge": None})
    db.commit()

    return {
        "passed": passed,
        "feedback": feedback,
        "xp_earned": xp_earned if passed else 0,
        "badge": badge if passed else None,
        "mission_status": mission.status,
    }
