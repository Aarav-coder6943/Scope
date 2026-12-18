"""Features that turn the former placeholder screens into real functionality:
Study Plans, Knowledge Hub, Profile Builder, Wellness, Parent Reports,
Teacher Dashboard.

Design notes:
- AI is used where generation genuinely adds value (plans, recommendations,
  narrative reports, affirmations) and every AI result is validated before
  being persisted or shown.
- Parent reports are built ONLY from real recorded activity; the narrative is
  a template fallback if the AI is unavailable, and the response says which
  one was used.
- Teacher overview aggregates real cross-session numbers with no PII.
"""
import json
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import content
from app import models
from app.database import get_db
from app.schemas import StudyPlanRequest, ProfileBuilderRequest
from app.services import ai
from app.services.context import get_learning_context, award_xp
from app.services.errors import ai_http_error
from app.services.normalize import as_str, as_str_list, as_int, as_dict_list

router = APIRouter(prefix="/api/growth", tags=["growth"])

_JUNK_TOPICS = {"", "none", "unknown topic", "n/a"}


def _clean_topic(topic) -> str:
    t = as_str(topic)
    return "" if t.lower() in _JUNK_TOPICS else t


def _get_session(session_id: str, db: Session) -> models.UserSession:
    session = db.query(models.UserSession).filter(models.UserSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


# ---------------- Study Plans ----------------

@router.post("/study-plan")
async def create_study_plan(data: StudyPlanRequest, db: Session = Depends(get_db)):
    session = _get_session(data.session_id, db)
    goal = as_str(data.goal)[:300]
    if not goal:
        raise HTTPException(status_code=400, detail="Please describe your study goal")
    hours = as_int(data.hours_per_day, default=2, lo=1, hi=8)
    ctx = get_learning_context(db, data.session_id)

    try:
        result = await ai.generate_study_plan(
            student_name=session.nickname or session.student_name,
            student_class=session.student_class,
            curriculum=session.curriculum,
            current_topic=ctx.get("topic"),
            goal=goal,
            hours_per_day=hours,
        )
    except Exception as e:  # noqa: BLE001
        raise ai_http_error(e, "Study plan generation failed")

    plan = {
        "daily_schedule": [
            {
                "block": as_str(item.get("block"), "Study block"),
                "activity": as_str(item.get("activity")),
                "subject": as_str(item.get("subject"), ""),
            }
            for item in as_dict_list(result.get("daily_schedule"), max_items=12)
            if as_str(item.get("activity"))
        ],
        "weekly_focus": [
            {"day": as_str(item.get("day"), ""), "focus": as_str(item.get("focus"))}
            for item in as_dict_list(result.get("weekly_focus"), max_items=7)
            if as_str(item.get("focus"))
        ],
        "tips": as_str_list(result.get("tips"), max_items=6),
    }
    if not plan["daily_schedule"]:
        raise HTTPException(status_code=502, detail="Could not build a plan. Please try again.")

    record = models.StudyPlan(
        session_id=data.session_id,
        title=as_str(result.get("title"), f"Study Plan for {goal[:40]}"),
        goal=goal,
        hours_per_day=hours,
        plan=json.dumps(plan),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    award_xp(db, data.session_id, 10)

    return {
        "id": record.id,
        "title": record.title,
        "goal": goal,
        "hours_per_day": hours,
        **plan,
        "created_at": str(record.created_at),
    }


@router.get("/study-plans/{session_id}")
def list_study_plans(session_id: str, db: Session = Depends(get_db)):
    plans = (
        db.query(models.StudyPlan)
        .filter(models.StudyPlan.session_id == session_id)
        .order_by(models.StudyPlan.created_at.desc())
        .limit(10)
        .all()
    )
    out = []
    for p in plans:
        try:
            body = json.loads(p.plan) if p.plan else {}
        except json.JSONDecodeError:
            body = {}
        out.append(
            {
                "id": p.id,
                "title": p.title,
                "goal": p.goal,
                "hours_per_day": p.hours_per_day,
                "created_at": str(p.created_at),
                **body,
            }
        )
    return out


# ---------------- Knowledge Hub (curated, quota-free) ----------------

@router.get("/resources")
def get_resources():
    return content.RESOURCES


# ---------------- Wellness ----------------

@router.get("/wellness")
def get_wellness():
    return {
        "stress_tips": content.STRESS_TIPS,
        "breathing_exercise": content.BREATHING_EXERCISE,
    }


@router.post("/affirmations")
async def get_affirmations(data: dict, db: Session = Depends(get_db)):
    session = _get_session(as_str(data.get("session_id")), db)
    focus = as_str(data.get("focus"), "confidence and steady effort")[:120]
    name = session.nickname or session.student_name or "student"
    try:
        affirmations = await ai.generate_affirmations(name, focus)
        if affirmations:
            return {"affirmations": affirmations, "source": "ai"}
    except Exception:  # noqa: BLE001 - curated fallback is intentional
        pass
    return {"affirmations": content.FALLBACK_AFFIRMATIONS, "source": "curated"}


# ---------------- Profile Builder ----------------

def _latest_psychometric(db: Session, session_id: str):
    return (
        db.query(models.PsychometricTest)
        .filter(models.PsychometricTest.session_id == session_id)
        .order_by(models.PsychometricTest.created_at.desc())
        .first()
    )


@router.post("/profile")
async def build_profile(data: ProfileBuilderRequest, db: Session = Depends(get_db)):
    session = _get_session(data.session_id, db)
    interests = as_str_list(data.interests, max_items=10)
    goals = as_str_list(data.goals, max_items=10)
    if not interests and not goals:
        raise HTTPException(status_code=400, detail="Add at least one interest or goal")

    ctx = get_learning_context(db, data.session_id)
    test = _latest_psychometric(db, data.session_id) if data.use_psychometric else None

    psych_lines = []
    if test:
        psych_lines.append(f"- Career profile (from their own completed assessment): {test.dominant_type or 'n/a'}")
        try:
            careers = json.loads(test.top_careers) if test.top_careers else []
            titles = [c.get("title") for c in careers if isinstance(c, dict) and c.get("title")][:5]
            if titles:
                psych_lines.append(f"- Careers that matched in that assessment: {', '.join(titles)}")
        except json.JSONDecodeError:
            pass
        if test.learning_roadmap:
            psych_lines.append(f"- Their learning roadmap from the assessment is recorded and being followed.")

    profile_context = (
        f"Student: {session.nickname or session.student_name}, "
        f"Class {session.student_class or 'unknown'}, Curriculum: {session.curriculum or 'unknown'}\n"
        f"Stated interests: {', '.join(interests) if interests else 'none stated'}\n"
        f"Stated goals: {', '.join(goals) if goals else 'none stated'}\n"
        f"Currently studying: {ctx.get('topic') or 'nothing specific yet'}\n"
        + ("\n".join(psych_lines) if psych_lines else "- No career assessment completed yet.")
    )

    try:
        result = await ai.generate_profile_recommendations(profile_context)
    except Exception as e:  # noqa: BLE001
        raise ai_http_error(e, "Profile recommendations failed")

    recommendations = {
        "competitions": [
            {
                "name": as_str(c.get("name")),
                "why": as_str(c.get("why")),
                "when": as_str(c.get("when")),
            }
            for c in as_dict_list(result.get("competitions"), required_key="name", max_items=6)
        ],
        "entrance_exams": [
            {
                "name": as_str(c.get("name")),
                "purpose": as_str(c.get("purpose")),
                "when_to_start": as_str(c.get("when_to_start")),
            }
            for c in as_dict_list(result.get("entrance_exams"), required_key="name", max_items=6)
        ],
        "university_goals": [
            {"path": as_str(c.get("path")), "note": as_str(c.get("note"))}
            for c in as_dict_list(result.get("university_goals"), required_key="path", max_items=6)
        ],
        "skill_bets": as_str_list(result.get("skill_bets"), max_items=6),
        "disclaimer": as_str(
            result.get("disclaimer"),
            "Guidance based on your stated interests and activities — not a guarantee.",
        ),
    }

    record = models.ProfilePlan(
        session_id=data.session_id,
        interests=json.dumps(interests),
        goals=json.dumps(goals),
        used_psychometric=1 if test else 0,
        recommendations=json.dumps(recommendations),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    award_xp(db, data.session_id, 15)

    return {
        "id": record.id,
        "interests": interests,
        "goals": goals,
        "used_psychometric": bool(test),
        **recommendations,
        "created_at": str(record.created_at),
    }


@router.get("/profile/{session_id}")
def latest_profile(session_id: str, db: Session = Depends(get_db)):
    record = (
        db.query(models.ProfilePlan)
        .filter(models.ProfilePlan.session_id == session_id)
        .order_by(models.ProfilePlan.created_at.desc())
        .first()
    )
    if not record:
        return {"id": None}
    try:
        rec = json.loads(record.recommendations) if record.recommendations else {}
    except json.JSONDecodeError:
        rec = {}
    return {
        "id": record.id,
        "interests": json.loads(record.interests) if record.interests else [],
        "goals": json.loads(record.goals) if record.goals else [],
        "used_psychometric": bool(record.used_psychometric),
        "created_at": str(record.created_at),
        **rec,
    }


# ---------------- Parent Reports ----------------

def _collect_activity(db: Session, session_id: str) -> dict:
    """Aggregate REAL recorded activity for a session. Nothing is invented."""

    def _loads(v):
        try:
            parsed = json.loads(v) if v else []
            return parsed if isinstance(parsed, list) else []
        except json.JSONDecodeError:
            return []

    scans = db.query(models.TextbookScan).filter(models.TextbookScan.session_id == session_id).all()
    missions = db.query(models.Mission).filter(models.Mission.session_id == session_id).all()
    achievements = db.query(models.Achievement).filter(models.Achievement.session_id == session_id).all()
    chat_count = db.query(models.ChatMessage).filter(models.ChatMessage.session_id == session_id).count()
    class_summaries = db.query(models.ClassSummary).filter(models.ClassSummary.session_id == session_id).count()
    chapter_summaries = db.query(models.ChapterSummary).filter(models.ChapterSummary.session_id == session_id).count()
    object_focus = db.query(models.ObjectFocus).filter(models.ObjectFocus.session_id == session_id).count()
    test = _latest_psychometric(db, session_id)

    dates = set()
    for model in (models.TextbookScan, models.Mission, models.ChatMessage,
                  models.ClassSummary, models.ObjectFocus, models.PsychometricTest):
        for (ts,) in db.query(model.created_at).filter(model.session_id == session_id).all():
            if ts:
                dates.add(ts.date().isoformat())
    # The session's own last activity is a real recorded signal too (it counts
    # logins and activity that produced no child rows, e.g. study plans).
    session_row = db.query(models.UserSession).filter(
        models.UserSession.id == session_id).first()
    if session_row and session_row.last_active:
        dates.add(session_row.last_active.date().isoformat())

    completed = [m for m in missions if m.status == "completed"]
    stats = {
        "student": None,  # filled by caller (kept out of this function for clarity)
        "xp": None,
        "streak": None,
        "days_active": len(dates),
        "textbook_scans": len(scans),
        "topics_studied": [t for t in (_clean_topic(s.topic) for s in scans) if t][:10],
        "missions_generated": len(missions),
        "missions_completed": len(completed),
        "mission_titles_completed": [m.title for m in completed if m.title][:5],
        "achievements": [
            {"name": a.badge_name, "icon": a.badge_icon} for a in achievements
        ],
        "class_summaries": class_summaries,
        "chapter_summaries": chapter_summaries,
        "object_explorations": object_focus,
        "chat_questions": chat_count,
        "career_assessment": None,
    }
    if test:
        careers = [c.get("title") for c in _loads(test.top_careers) if isinstance(c, dict) and c.get("title")][:5]
        stats["career_assessment"] = {
            "type": test.dominant_type or "",
            "confidence": test.confidence_score,
            "matching_careers": careers,
        }
    return stats


def _template_narrative(stats: dict) -> str:
    parts = []
    if stats.get("topics_studied"):
        parts.append(
            f"{stats['student']} has been studying {', '.join(stats['topics_studied'][:3])} "
            f"in the app, completing {stats['textbook_scans']} textbook scan(s)."
        )
    else:
        parts.append(f"{stats['student']} has just started using Scope — the journey is beginning.")
    if stats.get("missions_completed"):
        parts.append(
            f"They completed {stats['missions_completed']} of {stats['missions_generated']} learning missions"
            + (f" (e.g. {'; '.join(stats['mission_titles_completed'][:2])})" if stats.get("mission_titles_completed") else "")
            + "."
        )
    if stats.get("chat_questions"):
        parts.append(f"They asked {stats['chat_questions']} questions to the AI tutor.")
    if stats.get("career_assessment"):
        parts.append(
            f"They completed a career interest assessment suggesting a '{stats['career_assessment']['type']}' profile."
        )
    parts.append(
        f"Weekly suggestion: ask them to explain one topic they studied this week in their own words — "
        f"explaining aloud is one of the strongest ways to fix learning in memory."
    )
    return " ".join(parts)


@router.post("/parent-report/{session_id}")
async def create_parent_report(session_id: str, db: Session = Depends(get_db)):
    session = _get_session(session_id, db)
    stats = _collect_activity(db, session_id)
    stats["student"] = session.nickname or session.student_name or "Your child"
    stats["xp"] = session.xp or 0
    stats["streak"] = session.streak or 0

    narrative = None
    source = "template"
    try:
        report_context = json.dumps(stats, indent=2)
        narrative = await ai.generate_parent_report_narrative(report_context)
        if narrative and len(narrative.strip()) > 40:
            narrative = narrative.strip()
            source = "ai"
        else:
            narrative = None
    except Exception:  # noqa: BLE001 - template fallback is intentional & honest
        narrative = None
    if not narrative:
        narrative = _template_narrative(stats)

    record = models.ParentReport(
        session_id=session_id,
        stats=json.dumps(stats),
        narrative=narrative,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "id": record.id,
        "stats": stats,
        "narrative": narrative,
        "source": source,
        "created_at": str(record.created_at),
    }


@router.get("/parent-report/{session_id}")
def latest_parent_report(session_id: str, db: Session = Depends(get_db)):
    record = (
        db.query(models.ParentReport)
        .filter(models.ParentReport.session_id == session_id)
        .order_by(models.ParentReport.created_at.desc())
        .first()
    )
    if not record:
        return {"id": None}
    try:
        stats = json.loads(record.stats) if record.stats else {}
    except json.JSONDecodeError:
        stats = {}
    return {
        "id": record.id,
        "stats": stats,
        "narrative": record.narrative or "",
        "source": "stored",
        "created_at": str(record.created_at),
    }


# ---------------- Teacher Dashboard (real aggregates, no PII) ----------------

@router.get("/teacher-overview")
def teacher_overview(db: Session = Depends(get_db)):
    students = db.query(models.UserSession).all()
    total_students = len(students)
    total_xp = sum(s.xp or 0 for s in students)
    cutoff = datetime.utcnow() - timedelta(days=7)
    active_7d = len([s for s in students if s.last_active and s.last_active >= cutoff])

    class_distribution: dict[str, int] = {}
    curriculum_distribution: dict[str, int] = {}
    for s in students:
        if s.student_class:
            class_distribution[str(s.student_class)] = class_distribution.get(str(s.student_class), 0) + 1
        if s.curriculum:
            curriculum_distribution[s.curriculum] = curriculum_distribution.get(s.curriculum, 0) + 1

    missions_completed = db.query(models.Mission).filter(models.Mission.status == "completed").count()
    missions_total = db.query(models.Mission).count()
    scans = db.query(models.TextbookScan).all()
    psych_count = db.query(models.PsychometricTest).count()
    chat_count = db.query(models.ChatMessage).count()
    summaries = db.query(models.ClassSummary).count() + db.query(models.ChapterSummary).count()

    topic_counts: dict[str, int] = {}
    junk_topics = {"", "none", "unknown topic", "n/a"}
    for scan in scans:
        topic = (scan.topic or "").strip()
        if topic.lower() not in junk_topics:
            topic_counts[topic] = topic_counts.get(topic, 0) + 1
    top_topics = sorted(topic_counts.items(), key=lambda kv: kv[1], reverse=True)[:8]

    return {
        "generated_at": str(datetime.utcnow()),
        "total_students": total_students,
        "active_last_7_days": active_7d,
        "total_xp_earned": total_xp,
        "average_xp": round(total_xp / total_students, 1) if total_students else 0,
        "missions_generated": missions_total,
        "missions_completed": missions_completed,
        "textbook_scans": len(scans),
        "class_chapter_summaries": summaries,
        "chat_messages": chat_count,
        "psychometric_completed": psych_count,
        "class_distribution": class_distribution,
        "curriculum_distribution": curriculum_distribution,
        "top_topics": [{"topic": t, "scans": c} for t, c in top_topics],
    }
