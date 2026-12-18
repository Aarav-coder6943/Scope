import json
import os
import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app import models
from app.schemas import TextbookAnalysisResponse, ObjectFocusRequest, ObjectFocusResponse
from app.services import ai
from app.services.context import get_learning_context, award_xp, check_and_award_achievement
from app.services.errors import ai_http_error
from app.services.normalize import as_str, as_str_list, as_dict_list
from app.config import settings

router = APIRouter(prefix="/api/scan", tags=["scan"])

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


MAX_UPLOAD_BYTES = 15 * 1024 * 1024  # 15 MB safety cap


async def _save_upload(file: UploadFile) -> tuple[bytes, str, str]:
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File too large (max 15 MB)")
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")
    ext = (file.filename or "image.jpg").split(".")[-1][:10] or "jpg"
    filename = f"{uuid.uuid4()}.{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(content)
    mime = file.content_type or "image/jpeg"
    return content, mime, filepath


@router.post("/textbook", response_model=TextbookAnalysisResponse)
async def scan_textbook(
    session_id: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not settings.any_ai_configured:
        raise HTTPException(status_code=500, detail="AI is not configured. Set GEMINI_API_KEY or GROQ_API_KEY in the server environment.")

    session = db.query(models.UserSession).filter(models.UserSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    image_bytes, mime, filepath = await _save_upload(file)

    try:
        analysis = await ai.analyze_textbook_image(image_bytes, mime)
    except Exception as e:  # noqa: BLE001
        raise ai_http_error(e, "Analysis failed")

    topic = as_str(analysis.get("topic"), "Unknown Topic")[:200]
    subtopics = as_str_list(analysis.get("subtopics"))
    concepts = as_str_list(analysis.get("concepts"))
    keywords = as_str_list(analysis.get("keywords"))
    difficulty = as_str(analysis.get("difficulty"), "intermediate").lower()[:20]
    if difficulty not in ("beginner", "intermediate", "advanced"):
        difficulty = "intermediate"

    scan = models.TextbookScan(
        session_id=session_id,
        topic=topic,
        subtopics=json.dumps(subtopics),
        concepts=json.dumps(concepts),
        keywords=json.dumps(keywords),
        difficulty=difficulty,
        raw_analysis=json.dumps(analysis),
        image_path=filepath,
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)

    award_xp(db, session_id, 25)
    check_and_award_achievement(
        db, session_id, "First Scan", "📚", "Scanned your first textbook page"
    )

    return TextbookAnalysisResponse(
        id=scan.id,
        topic=scan.topic,
        subtopics=subtopics,
        concepts=concepts,
        keywords=keywords,
        difficulty=scan.difficulty,
        raw_analysis=scan.raw_analysis,
    )


@router.post("/object", response_model=ObjectFocusResponse)
async def analyze_object(
    data: ObjectFocusRequest,
    db: Session = Depends(get_db),
):
    if not settings.any_ai_configured:
        raise HTTPException(status_code=500, detail="AI is not configured. Set GEMINI_API_KEY or GROQ_API_KEY in the server environment.")
    if not (data.object_name or "").strip():
        raise HTTPException(status_code=400, detail="Enter an object name to analyze")

    session = db.query(models.UserSession).filter(models.UserSession.id == data.session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    ctx = get_learning_context(db, data.session_id)
    learning_context = ""
    if ctx.get("topic"):
        learning_context = (
            f"The student is studying: {ctx['topic']}. "
            f"Key concepts: {', '.join(ctx.get('concepts', []))}. "
            "Connect the object to these concepts when relevant."
        )

    try:
        analysis = await ai.analyze_object_focus(data.object_name, learning_context)
    except Exception as e:  # noqa: BLE001
        raise ai_http_error(e, "Analysis failed")

    object_name = as_str(data.object_name, "Object")[:120]
    concepts = as_str_list(analysis.get("concepts"))
    explanations = [
        {
            "concept": as_str(item.get("concept"), "Concept"),
            "explanation": as_str(item.get("explanation")),
            "formula": as_str(item.get("formula")) or None,
        }
        for item in as_dict_list(analysis.get("explanations"), max_items=12)
        if as_str(item.get("explanation"))
    ]
    examples = as_str_list(analysis.get("real_world_examples"))

    focus = models.ObjectFocus(
        session_id=data.session_id,
        object_name=object_name,
        concepts=json.dumps(concepts),
        explanations=json.dumps(explanations),
        real_world_examples=json.dumps(examples),
        raw_analysis=json.dumps(analysis),
    )
    db.add(focus)
    db.commit()
    db.refresh(focus)

    award_xp(db, data.session_id, 20)

    return ObjectFocusResponse(
        id=focus.id,
        object_name=object_name,
        concepts=concepts,
        explanations=explanations,
        real_world_examples=examples,
    )


@router.post("/chapter")
async def scan_chapter(
    session_id: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not settings.any_ai_configured:
        raise HTTPException(status_code=500, detail="AI is not configured. Set GEMINI_API_KEY or GROQ_API_KEY in the server environment.")

    session = db.query(models.UserSession).filter(models.UserSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    image_bytes, mime, _ = await _save_upload(file)

    try:
        analysis = await ai.analyze_chapter_image(image_bytes, mime)
    except Exception as e:  # noqa: BLE001
        raise ai_http_error(e, "Analysis failed")

    chapter_title = as_str(analysis.get("chapter_title"), "Chapter")[:200]
    summary = as_str(analysis.get("summary"))
    key_concepts = as_str_list(analysis.get("key_concepts"))
    definitions = as_str_list(analysis.get("definitions"))
    formulas = as_str_list(analysis.get("formulas"))
    exam_notes = as_str(analysis.get("exam_notes"))
    likely_questions = as_str_list(analysis.get("likely_questions"))

    summary_row = models.ChapterSummary(
        session_id=session_id,
        chapter_title=chapter_title,
        summary=summary,
        key_concepts=json.dumps(key_concepts),
        definitions=json.dumps(definitions),
        formulas=json.dumps(formulas),
        exam_notes=exam_notes,
        likely_questions=json.dumps(likely_questions),
    )
    db.add(summary_row)
    db.commit()
    db.refresh(summary_row)

    award_xp(db, session_id, 40)

    return {
        "id": summary_row.id,
        "chapter_title": chapter_title,
        "summary": summary,
        "key_concepts": key_concepts,
        "definitions": definitions,
        "formulas": formulas,
        "exam_notes": exam_notes,
        "likely_questions": likely_questions,
    }
