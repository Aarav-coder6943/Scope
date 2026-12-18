import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models
from app.schemas import (
    PsychometricQuestionResponse,
    PsychometricAnswerRequest,
    PsychometricResultResponse,
)
from app.services import ai
from app.services.context import award_xp, check_and_award_achievement
from app.services.errors import ai_http_error
from app.services.normalize import as_str, as_str_list, as_int, as_dict_list
from app.config import settings

router = APIRouter(prefix="/api/psychometric", tags=["psychometric"])

MAX_QUESTIONS = 30
MAX_ANSWERS = 60


def _normalize_questions(raw_questions: list) -> list[dict]:
    """Model output is untrusted: keep only well-formed questions."""
    out: list[dict] = []
    for i, q in enumerate(as_dict_list(raw_questions, max_items=MAX_QUESTIONS)):
        question_text = as_str(q.get("question") or q.get("text"))
        options = []
        for o in as_dict_list(q.get("options"), max_items=6):
            text = as_str(o.get("text"))
            if not text:
                continue
            weight = o.get("weight")
            clean_weight = {}
            if isinstance(weight, dict):
                for k, v in weight.items():
                    try:
                        clean_weight[as_str(k)[:8]] = float(v)
                    except (TypeError, ValueError):
                        continue
            options.append({"text": text[:300], "weight": clean_weight})
        if question_text and len(options) >= 2:
            out.append({
                "id": as_int(q.get("id"), default=i + 1, lo=1),
                "question": question_text[:500],
                "options": options,
            })
    return out


def _test_to_response(test: models.PsychometricTest) -> dict:
    def _loads(value):
        try:
            parsed = json.loads(value) if value else []
            return parsed if isinstance(parsed, list) else []
        except json.JSONDecodeError:
            return []

    def _loads_str(value):
        return [v for v in as_str_list(_loads(value)) if v]

    top_careers = [
        {
            "title": as_str(c.get("title")),
            "fit_reason": as_str(c.get("fit_reason")),
            "required_skills": as_str_list(c.get("required_skills")),
            "beginner_project": as_str(c.get("beginner_project")),
        }
        for c in as_dict_list(_loads(test.top_careers), required_key="title", max_items=10)
    ]
    return {
        "id": test.id,
        "dominant_type": test.dominant_type or "",
        "secondary_traits": _loads_str(test.secondary_traits),
        "confidence_score": as_int(test.confidence_score, default=0, lo=0, hi=100),
        "reasoning": test.reasoning or "",
        "top_careers": top_careers,
        "skill_paths": _loads_str(test.skill_paths),
        "learning_roadmap": _loads_str(test.learning_roadmap),
        "stream_recommendation": getattr(test, "stream_recommendation", None) or None,
        "subject_recommendations": _loads_str(getattr(test, "subject_recommendations", None)),
    }


@router.post("/questions", response_model=PsychometricQuestionResponse)
async def get_questions(force: bool = False, db: Session = Depends(get_db)):
    if not settings.any_ai_configured:
        raise HTTPException(status_code=500, detail="AI is not configured. Set GEMINI_API_KEY or GROQ_API_KEY in the server environment.")

    try:
        result = await ai.generate_psychometric_questions(force=force)
    except Exception as e:  # noqa: BLE001
        raise ai_http_error(e, "Question generation failed")

    questions = _normalize_questions(result.get("questions"))
    if not questions:
        raise HTTPException(status_code=502, detail="Could not generate assessment questions. Please try again.")
    return PsychometricQuestionResponse(questions=questions)


@router.post("/analyze", response_model=PsychometricResultResponse)
async def analyze_test(data: PsychometricAnswerRequest, db: Session = Depends(get_db)):
    if not settings.any_ai_configured:
        raise HTTPException(status_code=500, detail="AI is not configured. Set GEMINI_API_KEY or GROQ_API_KEY in the server environment.")

    session = db.query(models.UserSession).filter(models.UserSession.id == data.session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    answers = [
        {
            "question_id": as_int(a.get("question_id"), default=i + 1, lo=1),
            "selected": as_str(a.get("selected"))[:300],
            "weight": a.get("weight") if isinstance(a.get("weight"), dict) else {},
        }
        for i, a in enumerate(as_dict_list(data.answers, max_items=MAX_ANSWERS))
        if as_str(a.get("selected"))
    ]
    if len(answers) < 3:
        raise HTTPException(
            status_code=400,
            detail="Please answer at least 3 questions before submitting",
        )

    try:
        result = await ai.analyze_psychometric_results(answers)
    except Exception as e:  # noqa: BLE001
        raise ai_http_error(e, "Analysis failed")

    dominant_type = as_str(result.get("dominant_type"), "Balanced Explorer")[:200]
    secondary_traits = as_str_list(result.get("secondary_traits"), max_items=6)
    confidence = as_int(result.get("confidence_score"), default=50, lo=0, hi=100)
    reasoning = as_str(result.get("reasoning"))
    top_careers = [
        {
            "title": as_str(c.get("title")),
            "fit_reason": as_str(c.get("fit_reason")),
            "required_skills": as_str_list(c.get("required_skills")),
            "beginner_project": as_str(c.get("beginner_project")),
        }
        for c in as_dict_list(result.get("top_careers"), required_key="title", max_items=10)
    ]
    skill_paths = as_str_list(result.get("skill_paths"), max_items=8)
    learning_roadmap = as_str_list(result.get("learning_roadmap"), max_items=10)
    stream_rec = as_str(result.get("stream_recommendation")) or None
    subjects = as_str_list(result.get("subject_recommendations"), max_items=8)

    test = models.PsychometricTest(
        session_id=data.session_id,
        dominant_type=dominant_type,
        secondary_traits=json.dumps(secondary_traits),
        confidence_score=confidence,
        reasoning=reasoning,
        top_careers=json.dumps(top_careers),
        skill_paths=json.dumps(skill_paths),
        learning_roadmap=json.dumps(learning_roadmap),
        stream_recommendation=stream_rec,
        subject_recommendations=json.dumps(subjects),
        raw_responses=json.dumps(answers),
    )
    db.add(test)
    db.commit()
    db.refresh(test)

    award_xp(db, data.session_id, 100)
    check_and_award_achievement(
        db, data.session_id, "Self Discovery", "🧠",
        "Completed the Psychometric Career Test"
    )

    return PsychometricResultResponse(
        id=test.id,
        dominant_type=dominant_type,
        secondary_traits=secondary_traits,
        confidence_score=confidence,
        reasoning=reasoning,
        top_careers=top_careers,
        skill_paths=skill_paths,
        learning_roadmap=learning_roadmap,
        stream_recommendation=stream_rec,
        subject_recommendations=subjects,
    )


@router.get("/{session_id}/latest")
def latest_result(session_id: str, db: Session = Depends(get_db)):
    test = (
        db.query(models.PsychometricTest)
        .filter(models.PsychometricTest.session_id == session_id)
        .order_by(models.PsychometricTest.created_at.desc())
        .first()
    )
    if not test:
        return {"id": None}
    return _test_to_response(test)
