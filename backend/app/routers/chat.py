import json

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import get_db, SessionLocal
from app import models
from app.schemas import ChatRequest, ChatResponse
from app.services import ai
from app.services.context import get_learning_context, award_xp, check_and_award_achievement
from app.services.errors import ai_http_error
from app.config import settings

router = APIRouter(prefix="/api/chat", tags=["chat"])

VALID_MODES = {
    "inquiry", "scientist", "everyday", "story", "mission",
    "game", "english", "translate",
}
MAX_MESSAGE_LEN = 4000


@router.post("", response_model=ChatResponse)
async def chat(data: ChatRequest, db: Session = Depends(get_db)):
    if not settings.any_ai_configured:
        raise HTTPException(status_code=500, detail="AI is not configured. Set GEMINI_API_KEY or GROQ_API_KEY in the server environment.")

    message = (data.message or "").strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    message = message[:MAX_MESSAGE_LEN]

    session = db.query(models.UserSession).filter(models.UserSession.id == data.session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    mode = data.mode if data.mode in VALID_MODES else "inquiry"
    context = get_learning_context(db, data.session_id)

    history_msgs = (
        db.query(models.ChatMessage)
        .filter(models.ChatMessage.session_id == data.session_id)
        .order_by(models.ChatMessage.created_at.desc())
        .limit(200)
        .all()
    )
    history_msgs = list(reversed(history_msgs))
    history = [{"role": m.role, "content": m.content} for m in history_msgs]

    user_msg = models.ChatMessage(
        session_id=data.session_id,
        role="user",
        content=message,
        mode=mode,
    )
    db.add(user_msg)
    db.commit()

    try:
        if mode == "translate":
            target = "hindi"
            if "punjabi" in message.lower():
                target = "punjabi"
            elif "english" in message.lower():
                target = "english"
            reply = await ai.translate_text(message, target)
        elif mode == "english":
            help_type = "explain"
            lower = message.lower()
            if "simplify" in lower:
                help_type = "simplify"
            elif "vocabulary" in lower or "vocab" in lower:
                help_type = "vocabulary"
            elif "practice" in lower:
                help_type = "practice"
            elif "pronunciation" in lower or "pronounce" in lower:
                help_type = "pronunciation"
            reply = await ai.english_help(message, help_type)
        else:
            reply = await ai.chat_with_context(
                message, mode, context, history
            )
    except Exception as e:  # noqa: BLE001
        raise ai_http_error(e, "Chat failed")

    assistant_msg = models.ChatMessage(
        session_id=data.session_id,
        role="assistant",
        content=reply,
        mode=mode,
    )
    db.add(assistant_msg)
    db.commit()

    xp = award_xp(db, data.session_id, 10)
    if len(history_msgs) >= 10:
        check_and_award_achievement(
            db, data.session_id, "Deep Thinker", "🧠", "Had 10+ science conversations"
        )

    return ChatResponse(reply=reply, mode=mode, xp_earned=10)


def _sse(payload: dict) -> str:
    return "data: " + json.dumps(payload) + "\n\n"


@router.post("/stream")
async def chat_stream(data: ChatRequest, db: Session = Depends(get_db)):
    """Same chat pipeline as POST /api/chat, streamed as Server-Sent Events.

    Events: {"delta": "..."} while generating, then {"done": true, "xp_earned": 10}.
    Failures after the stream has started arrive as {"error": "..."} with a
    message that is safe to show to the student.
    """
    if not settings.any_ai_configured:
        raise HTTPException(status_code=500, detail="AI is not configured. Set GEMINI_API_KEY or GROQ_API_KEY in the server environment.")

    message = (data.message or "").strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    message = message[:MAX_MESSAGE_LEN]

    session = db.query(models.UserSession).filter(models.UserSession.id == data.session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    mode = data.mode if data.mode in VALID_MODES else "inquiry"
    context = get_learning_context(db, data.session_id)

    history_msgs = (
        db.query(models.ChatMessage)
        .filter(models.ChatMessage.session_id == data.session_id)
        .order_by(models.ChatMessage.created_at.desc())
        .limit(200)
        .all()
    )
    history_msgs = list(reversed(history_msgs))
    history = [{"role": m.role, "content": m.content} for m in history_msgs]

    db.add(models.ChatMessage(
        session_id=data.session_id, role="user", content=message, mode=mode,
    ))
    db.commit()

    async def event_stream():
        chunks: list[str] = []
        try:
            if mode == "translate":
                target = "hindi"
                if "punjabi" in message.lower():
                    target = "punjabi"
                elif "english" in message.lower():
                    target = "english"
                reply = await ai.translate_text(message, target)
                chunks.append(reply)
                yield _sse({"delta": reply})
            elif mode == "english":
                help_type = "explain"
                lower = message.lower()
                if "simplify" in lower:
                    help_type = "simplify"
                elif "vocabulary" in lower or "vocab" in lower:
                    help_type = "vocabulary"
                elif "practice" in lower:
                    help_type = "practice"
                elif "pronunciation" in lower or "pronounce" in lower:
                    help_type = "pronunciation"
                reply = await ai.english_help(message, help_type)
                chunks.append(reply)
                yield _sse({"delta": reply})
            else:
                async for chunk in ai.stream_chat(message, mode, context, history):
                    if chunk:
                        chunks.append(chunk)
                        yield _sse({"delta": chunk})
        except Exception as e:  # noqa: BLE001
            detail = ai_http_error(e, "Chat failed").detail
            yield _sse({"error": detail})
            return

        reply = "".join(chunks).strip()
        if not reply:
            yield _sse({"error": "The AI returned an empty response. Please try again."})
            return

        # Persist the completed reply in a fresh session: the request-scoped
        # one may already be closing while the response streams.
        with SessionLocal() as save_db:
            save_db.add(models.ChatMessage(
                session_id=data.session_id, role="assistant", content=reply, mode=mode,
            ))
            save_db.commit()
            award_xp(save_db, data.session_id, 10)
            if len(history_msgs) >= 10:
                check_and_award_achievement(
                    save_db, data.session_id, "Deep Thinker", "🧠", "Had 10+ science conversations"
                )

        yield _sse({"done": True, "xp_earned": 10})

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/{session_id}/history")
def get_chat_history(session_id: str, db: Session = Depends(get_db)):
    messages = (
        db.query(models.ChatMessage)
        .filter(models.ChatMessage.session_id == session_id)
        .order_by(models.ChatMessage.created_at.desc())
        .limit(200)
        .all()
    )
    messages = list(reversed(messages))
    return [
        {"id": m.id, "role": m.role, "content": m.content, "mode": m.mode, "created_at": str(m.created_at)}
        for m in messages
    ]
