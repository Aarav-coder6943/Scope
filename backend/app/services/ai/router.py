"""Central AI router — the single place provider selection happens.

Policy (predictable, configurable, never random per request):

* AI_PRIMARY_PROVIDER=auto (default) uses a static per-task table:
    - fast, light tasks (chat, translation, short text)      -> Groq first
    - complex reasoning / vision / long context              -> Gemini first
  AI_PRIMARY_PROVIDER=groq|gemini forces one provider for every task.
* AI_FALLBACK_PROVIDER=auto (default) uses the other provider; `none`
  disables fallback; groq|gemini forces it.
* On a transient failure (rate limit, timeout, capacity, bad credentials)
  the failing provider is put on a short cooldown so subsequent requests go
  straight to the healthy provider instead of paying double latency.
* Every call is timed and logged (task/provider/model/ms — never prompts,
  keys or response bodies).
"""
from __future__ import annotations

import logging
import time

from app.config import settings
from app.services.ai.errors import AIServiceError
from app.services.ai.providers import gemini as gemini_provider
from app.services.ai.providers import groq as groq_provider
from app.services.ai.providers.base import AIRequest

log = logging.getLogger("scope.ai")

# Task -> preferred provider when AI_PRIMARY_PROVIDER=auto.
# Groq-first: short/simple/latency-sensitive text work where its production
#   models are more than capable (and much faster).
# Gemini-first: tasks needing deeper reasoning, multimodal input or long
#   context, where quality matters more than raw latency.
GROQ_FIRST = {
    "chat",
    "translate",
    "english",
    "affirmations",
    "parent_narrative",
    "story",
    "game",
    "mission_generate",
    "class_content",
}
GEMINI_FIRST = {
    "vision_textbook",
    "vision_chapter",
    "class_audio",
    "psychometric_questions",
    "psychometric_analysis",
    "study_plan",
    "profile_recommendations",
    "mission_evaluate",
    "object_focus",
}

_PROVIDERS = {
    "gemini": gemini_provider,
    "groq": groq_provider,
}

# provider name -> unix time until which it is skipped after a transient failure
_cooldown_until: dict[str, float] = {}


def _other(provider: str) -> str:
    return "groq" if provider == "gemini" else "gemini"


def _available(provider: str) -> bool:
    if provider == "gemini":
        return settings.gemini_configured
    if provider == "groq":
        return settings.groq_configured
    return False


def _in_cooldown(provider: str) -> bool:
    return time.monotonic() < _cooldown_until.get(provider, 0.0)


def _mark_cooldown(provider: str, err: AIServiceError):
    if err.transient:
        _cooldown_until[provider] = time.monotonic() + settings.ai_cooldown_seconds


def clear_cooldowns():
    _cooldown_until.clear()


def route(task: str) -> tuple[str, str | None]:
    """Return (primary, fallback) providers for a task. Deterministic."""
    forced = (settings.ai_primary_provider or "auto").strip().lower()
    if forced in _PROVIDERS:
        primary = forced
    else:
        primary = "groq" if task in GROQ_FIRST else "gemini"

    fb_cfg = (settings.ai_fallback_provider or "auto").strip().lower()
    if fb_cfg == "none":
        fallback = None
    elif fb_cfg in _PROVIDERS:
        fallback = fb_cfg
    else:
        fallback = _other(primary)

    if not _available(primary):
        primary, fallback = fallback, None
    if fallback and (fallback == primary or not _available(fallback)):
        fallback = None
    if not primary or not _available(primary):
        raise AIServiceError(
            "No AI provider is configured. Add GEMINI_API_KEY or GROQ_API_KEY "
            "to the server environment.",
            status_code=500,
            retryable=False,
        )

    # Cooldown: skip a provider that just failed transiently, if the other
    # one is usable for this request.
    if _in_cooldown(primary):
        if fallback and not _in_cooldown(fallback):
            primary, fallback = fallback, None
        elif _in_cooldown(fallback or ""):
            # Both cooling down — try the primary anyway rather than failing
            # outright; its cooldown may be about to expire.
            pass
    return primary, fallback


async def _run(provider: str, req: AIRequest) -> str:
    return await _PROVIDERS[provider].complete(req)


def _log(task: str, provider: str, ms: int, ok: bool, fallback_used: bool = False):
    # Structured, key-free telemetry. No prompts, no response bodies.
    log.info(
        "ai task=%s provider=%s ms=%d ok=%d fallback=%d",
        task, provider, ms, 1 if ok else 0, 1 if fallback_used else 0,
    )


async def complete(req: AIRequest) -> str:
    """Run one AI request through the routing policy. Returns raw text."""
    primary, fallback = route(req.task)
    started = time.monotonic()
    try:
        text = await _run(primary, req)
        _log(req.task, primary, int((time.monotonic() - started) * 1000), ok=True)
        return text
    except AIServiceError as primary_err:
        primary_err.provider = primary
        _mark_cooldown(primary, primary_err)
        if not (primary_err.retryable and fallback):
            _log(req.task, primary, int((time.monotonic() - started) * 1000), ok=False)
            raise
        started_fb = time.monotonic()
        try:
            text = await _run(fallback, req)
            _log(
                req.task, fallback,
                int((time.monotonic() - started_fb) * 1000),
                ok=True, fallback_used=True,
            )
            return text
        except AIServiceError as fb_err:
            fb_err.provider = fallback
            _mark_cooldown(fallback, fb_err)
            _log(req.task, fallback, int((time.monotonic() - started_fb) * 1000), ok=False)
            # Surface the fallback provider's error: it is the provider that
            # was actually tried last and its message matches what happened.
            raise


async def stream(req: AIRequest):
    """Yield text chunks via the routing policy.

    Fallback only engages if the primary fails BEFORE the first token —
    mid-stream provider switches would produce incoherent output.
    """
    primary, fallback = route(req.task)
    started = time.monotonic()
    emitted = False
    try:
        async for chunk in _PROVIDERS[primary].stream(req):
            emitted = True
            yield chunk
        _log(req.task, primary, int((time.monotonic() - started) * 1000), ok=True)
        return
    except AIServiceError as primary_err:
        primary_err.provider = primary
        _mark_cooldown(primary, primary_err)
        if emitted or not (primary_err.retryable and fallback):
            _log(req.task, primary, int((time.monotonic() - started) * 1000), ok=False)
            raise
        started_fb = time.monotonic()
        async for chunk in _PROVIDERS[fallback].stream(req):
            emitted = True
            yield chunk
        _log(
            req.task, fallback,
            int((time.monotonic() - started_fb) * 1000),
            ok=True, fallback_used=True,
        )
