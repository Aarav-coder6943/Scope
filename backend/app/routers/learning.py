import json

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app import models
from app.schemas import (
    StoryRequest, StoryResponse,
    GameChallengeRequest, GameChallengeResponse,
    TranslationRequest, EnglishHelpRequest,
)
from app.services import ai
from app.services.context import get_learning_context, award_xp
from app.services.errors import ai_http_error
from app.services.normalize import as_str, as_str_list, as_int
from app.config import settings

router = APIRouter(prefix="/api/learning", tags=["learning"])

MAX_UPLOAD_BYTES = 20 * 1024 * 1024


@router.post("/story", response_model=StoryResponse)
async def generate_story(data: StoryRequest, db: Session = Depends(get_db)):
    if not settings.any_ai_configured:
        raise HTTPException(status_code=500, detail="AI is not configured. Set GEMINI_API_KEY or GROQ_API_KEY in the server environment.")

    ctx = get_learning_context(db, data.session_id)
    concept = data.concept or ctx.get("topic") or "Gravity"

    try:
        result = await ai.generate_story(concept)
    except Exception as e:  # noqa: BLE001
        raise ai_http_error(e, "Story generation failed")

    story = as_str(result.get("story"))
    if not story:
        raise HTTPException(status_code=502, detail="Could not create a story. Please try again.")

    award_xp(db, data.session_id, 20)

    return StoryResponse(
        title=as_str(result.get("title"), "Science Story")[:150],
        story=story,
        concept=as_str(result.get("concept"), concept)[:150],
    )


@router.post("/game", response_model=GameChallengeResponse)
async def generate_game(data: GameChallengeRequest, db: Session = Depends(get_db)):
    if not settings.any_ai_configured:
        raise HTTPException(status_code=500, detail="AI is not configured. Set GEMINI_API_KEY or GROQ_API_KEY in the server environment.")

    ctx = get_learning_context(db, data.session_id)
    concept = data.concept or ctx.get("topic") or "General Science"
    difficulty = ctx.get("difficulty", "intermediate")

    try:
        result = await ai.generate_game_challenge(
            data.game_type, concept, difficulty
        )
    except Exception as e:  # noqa: BLE001
        raise ai_http_error(e, "Game generation failed")

    challenge = as_str(result.get("challenge"))
    if not challenge:
        raise HTTPException(status_code=502, detail="Could not create a challenge. Please try again.")

    award_xp(db, data.session_id, 15)

    return GameChallengeResponse(
        challenge=challenge,
        hints=as_str_list(result.get("hints"), max_items=5),
        xp_reward=as_int(result.get("xp_reward"), default=30, lo=5, hi=100),
        game_type=as_str(result.get("game_type"), data.game_type)[:40],
    )


@router.post("/translate")
async def translate(data: TranslationRequest, db: Session = Depends(get_db)):
    if not settings.any_ai_configured:
        raise HTTPException(status_code=500, detail="AI is not configured. Set GEMINI_API_KEY or GROQ_API_KEY in the server environment.")
    if not (data.text or "").strip():
        raise HTTPException(status_code=400, detail="Enter text to translate")

    try:
        translated = await ai.translate_text(data.text[:6000], data.target_language)
    except Exception as e:  # noqa: BLE001
        raise ai_http_error(e, "Translation failed")

    award_xp(db, data.session_id, 5)
    return {"translated": translated, "target_language": data.target_language}


@router.post("/english")
async def english_help(data: EnglishHelpRequest, db: Session = Depends(get_db)):
    if not settings.any_ai_configured:
        raise HTTPException(status_code=500, detail="AI is not configured. Set GEMINI_API_KEY or GROQ_API_KEY in the server environment.")
    if not (data.text or "").strip():
        raise HTTPException(status_code=400, detail="Enter text to get help with")

    try:
        result = await ai.english_help(data.text[:6000], data.help_type)
    except Exception as e:  # noqa: BLE001
        raise ai_http_error(e, "English help failed")

    award_xp(db, data.session_id, 5)
    return {"result": result, "help_type": data.help_type}


@router.post("/class-summary")
async def class_summary(
    session_id: str = Form(...),
    file: UploadFile = File(None),
    text: str = Form(""),
    db: Session = Depends(get_db),
):
    if not settings.any_ai_configured:
        raise HTTPException(status_code=500, detail="AI is not configured. Set GEMINI_API_KEY or GROQ_API_KEY in the server environment.")

    try:
        if file and file.filename:
            content = await file.read(MAX_UPLOAD_BYTES + 1)
            if len(content) > MAX_UPLOAD_BYTES:
                raise HTTPException(status_code=413, detail="File too large (max 20 MB)")
            if not content:
                raise HTTPException(status_code=400, detail="Uploaded file is empty")
            mime = file.content_type or "audio/mpeg"
            if mime.startswith("audio") or mime.startswith("video"):
                analysis = await ai.analyze_class_audio(content, mime)
            else:
                analysis = await ai.analyze_class_content(content.decode("utf-8", errors="ignore"))
        elif text.strip():
            analysis = await ai.analyze_class_content(text[:20000])
        else:
            raise HTTPException(status_code=400, detail="Provide audio file or text")
    except HTTPException:
        raise
    except Exception as e:  # noqa: BLE001
        raise ai_http_error(e, "Summary failed")

    summary_text = as_str(analysis.get("summary"))
    if not summary_text:
        raise HTTPException(status_code=502, detail="Could not summarize the content. Please try again.")

    main_points = as_str_list(analysis.get("main_points"))
    key_terms = as_str_list(analysis.get("key_terms"))
    quiz_questions = as_str_list(analysis.get("quiz_questions"))
    revision_notes = as_str(analysis.get("revision_notes"))

    summary = models.ClassSummary(
        session_id=session_id,
        title=as_str(analysis.get("title"), "Class Recording")[:200],
        summary=summary_text,
        main_points=json.dumps(main_points),
        key_terms=json.dumps(key_terms),
        revision_notes=revision_notes,
        quiz_questions=json.dumps(quiz_questions),
    )
    db.add(summary)
    db.commit()
    db.refresh(summary)

    award_xp(db, session_id, 35)

    return {
        "id": summary.id,
        "title": summary.title,
        "summary": summary_text,
        "main_points": main_points,
        "key_terms": key_terms,
        "revision_notes": revision_notes,
        "quiz_questions": quiz_questions,
    }
