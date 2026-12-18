"""Translate service-layer errors into HTTP errors safe for the UI."""
from fastapi import HTTPException

from app.services.ai import AIServiceError


def ai_http_error(e: Exception, fallback: str) -> HTTPException:
    if isinstance(e, AIServiceError):
        return HTTPException(status_code=e.status_code, detail=e.user_message)
    return HTTPException(status_code=500, detail=f"{fallback}. Please try again.")
