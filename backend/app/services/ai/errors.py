"""AI-layer errors with messages safe to show to users.

Every provider failure funnels through a classifier here so routers never
surface raw provider stack traces, key material or HTTP bodies to the UI.
"""
from __future__ import annotations

from typing import Optional


class AIServiceError(Exception):
    """AI-layer failure with a message safe to show to the user.

    retryable  — worth trying the fallback provider for this failure.
    transient  — temporary condition (rate limit, timeout, capacity, auth
                 misconfiguration); the failing provider is put on a short
                 cooldown so later requests do not pay a double-latency penalty.
    """

    def __init__(
        self,
        user_message: str,
        status_code: int = 503,
        *,
        provider: Optional[str] = None,
        retryable: bool = True,
        transient: bool = False,
    ):
        super().__init__(user_message)
        self.user_message = user_message
        self.status_code = status_code
        self.provider = provider
        self.retryable = retryable
        self.transient = transient


# Backwards-compatible name: the codebase historically called this
# GeminiServiceError. It is now provider-agnostic.
GeminiServiceError = AIServiceError


class GroqHTTPError(Exception):
    """Internal signal: Groq returned a non-200 HTTP response."""

    def __init__(self, status_code: int, message: str = ""):
        super().__init__(message or f"Groq HTTP {status_code}")
        self.status_code = status_code
        self.message = message


# --------------------------------------------------------------------------
# Gemini classification (behaviour preserved from the original rescue work:
# friendly "busy / wait ~30s" messages, 503/504 statuses, no raw errors).
# --------------------------------------------------------------------------
def classify_gemini_error(exc: Exception) -> AIServiceError:
    import google.api_core.exceptions as gexc

    if isinstance(exc, AIServiceError):
        return exc
    if isinstance(exc, gexc.ResourceExhausted):
        return AIServiceError(
            "The AI service is busy right now (rate limit reached). "
            "Please wait about 30 seconds and try again.",
            transient=True,
        )
    if isinstance(exc, (gexc.DeadlineExceeded, TimeoutError)):
        return AIServiceError(
            "The AI service took too long to respond. Please try again.",
            status_code=504,
            transient=True,
        )
    if isinstance(exc, (gexc.ServiceUnavailable, gexc.TooManyRequests)):
        # Gemini free tier often returns 503 "high demand" or 429; both are
        # transient capacity issues the user can simply retry.
        return AIServiceError(
            "The AI service is busy right now. Please wait a few seconds and try again.",
            transient=True,
        )
    if isinstance(exc, (gexc.Unauthenticated, gexc.PermissionDenied)):
        return AIServiceError(
            "AI credentials were rejected. Check GEMINI_API_KEY in the server environment.",
            status_code=500,
            transient=True,
        )
    if isinstance(exc, gexc.NotFound):
        return AIServiceError(
            "The configured AI model is not available. Check GEMINI_MODEL in the server environment.",
            transient=True,
        )
    if isinstance(exc, gexc.InvalidArgument):
        return AIServiceError(
            "The AI request was rejected as invalid. Try different input.",
            status_code=400,
            retryable=False,
        )
    if isinstance(exc, gexc.GoogleAPICallError):
        return AIServiceError(
            "Could not reach the AI service. Check the network connection and try again.",
            transient=True,
        )
    return AIServiceError(
        f"The AI request failed unexpectedly ({type(exc).__name__}). Please try again."
    )


# --------------------------------------------------------------------------
# Groq classification (OpenAI-compatible REST API via httpx).
# --------------------------------------------------------------------------
def classify_groq_error(exc: Exception) -> AIServiceError:
    import httpx

    if isinstance(exc, AIServiceError):
        return exc
    if isinstance(exc, GroqHTTPError):
        status = exc.status_code
        if status in (401, 403):
            return AIServiceError(
                "AI credentials were rejected. Check GROQ_API_KEY in the server environment.",
                status_code=500,
                provider="groq",
                transient=True,
            )
        if status == 404:
            return AIServiceError(
                "The configured AI model is not available. Check GROQ_MODEL in the server environment.",
                provider="groq",
                transient=True,
            )
        if status == 429:
            return AIServiceError(
                "The AI service is busy right now (rate limit reached). "
                "Please wait about 30 seconds and try again.",
                provider="groq",
                transient=True,
            )
        if status == 400:
            return AIServiceError(
                "The AI request was rejected as invalid. Try different input.",
                status_code=400,
                provider="groq",
                retryable=False,
            )
        if status >= 500:
            return AIServiceError(
                "The AI service is busy right now. Please wait a few seconds and try again.",
                provider="groq",
                transient=True,
            )
        return AIServiceError(
            "The AI request failed. Please try again.",
            provider="groq",
            transient=True,
        )
    if isinstance(exc, (httpx.TimeoutException, TimeoutError)):
        return AIServiceError(
            "The AI service took too long to respond. Please try again.",
            status_code=504,
            provider="groq",
            transient=True,
        )
    if isinstance(exc, httpx.ConnectError):
        return AIServiceError(
            "Could not reach the AI service. Check the network connection and try again.",
            provider="groq",
            transient=True,
        )
    if isinstance(exc, httpx.HTTPError):
        return AIServiceError(
            "The AI service is temporarily unreachable. Please try again.",
            provider="groq",
            transient=True,
        )
    return AIServiceError(
        f"The AI request failed unexpectedly ({type(exc).__name__}). Please try again.",
        provider="groq",
    )
