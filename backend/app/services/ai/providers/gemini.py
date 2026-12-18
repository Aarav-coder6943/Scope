"""Gemini provider.

All model calls run in a worker thread (asyncio.to_thread) so a slow AI call
never blocks the FastAPI event loop — critical on a Raspberry Pi where every
concurrent request would otherwise freeze.

Key rotation: GEMINI_API_KEY is primary; GEMINI_API_KEY_2 / _3 are tried in
order when the current key is rate-limited (free-tier quota is per key).
Model fallback: when the primary model is exhausted or unavailable, the call
is retried once on GEMINI_FALLBACK_MODEL (its own quota pool). This is a
genuine key/model switch, never a fake response.
"""
from __future__ import annotations

import asyncio
from typing import Optional

import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold
from google.api_core import exceptions as gexc

from app.config import settings
from app.services.ai.errors import (
    AIServiceError,
    classify_gemini_error,
)
from app.services.ai.providers.base import AIRequest

SAFETY_SETTINGS = {
    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_ONLY_HIGH,
    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_ONLY_HIGH,
    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_ONLY_HIGH,
    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_ONLY_HIGH,
}

# Per-request timeouts (seconds). Vision/long generations get more headroom.
TIMEOUT_DEFAULT = 60
TIMEOUT_VISION = 90
TIMEOUT_LONG = 120

# The SDK's own retry is disabled (request_options retry=None) because it
# silently consumes the entire request budget: a fast 503 "high demand"
# becomes a 58s DEADLINE_EXCEEDED and the user is told "took too long"
# instead of "busy". The router already owns fallback + cooldown, so we do
# one quick, bounded in-process retry for capacity blips instead.
_CAPACITY_ERRORS = (gexc.ServiceUnavailable,)
_CAPACITY_RETRIES = 1
_CAPACITY_BACKOFF = 1.5

# Which configured key is currently in use (index into settings.gemini_keys).
_key_state = {"idx": 0}


def _configure():
    keys = settings.gemini_keys
    if keys:
        idx = min(_key_state["idx"], len(keys) - 1)
        genai.configure(api_key=keys[idx])


def _rotate_key() -> bool:
    """Advance to the next configured Gemini key. True if one was available."""
    keys = settings.gemini_keys
    if _key_state["idx"] < len(keys) - 1:
        _key_state["idx"] += 1
        return True
    return False


def reset_key_rotation():
    """Return to the primary key (used by tests)."""
    _key_state["idx"] = 0


def _classify(exc: Exception) -> AIServiceError:
    return classify_gemini_error(exc)


def _get_model(model_name: Optional[str] = None, system_instruction: Optional[str] = None):
    _configure()
    kwargs = {}
    if system_instruction:
        kwargs["system_instruction"] = system_instruction
    return genai.GenerativeModel(
        model_name=model_name or settings.gemini_model,
        safety_settings=SAFETY_SETTINGS,
        **kwargs,
    )


def _is_model_unavailable(exc: Exception) -> bool:
    """Errors worth retrying once on the fallback model.

    Free-tier quota is tracked per model: when the primary model is exhausted
    (429) or not available for this key (404), a second real Gemini model with
    its own quota pool often still works.
    """
    return isinstance(exc, (gexc.ResourceExhausted, gexc.NotFound))


async def _call_with_model_fallback(call, system: Optional[str] = None):
    """Run a blocking Gemini call with bounded retries.

    Ladder (max 3 attempts, deterministic):
      1. current key + primary model
      2. next configured key + primary model   (only on rate-limit)
      3. current key  + fallback model          (only on rate-limit/404)
    `call(model)` performs the blocking SDK call. Raises AIServiceError.
    """
    tried_fallback = False
    capacity_tries = 0
    while True:
        try:
            if system:
                return await asyncio.to_thread(
                    call, _get_model(system_instruction=system)
                )
            return await asyncio.to_thread(call, _get_model())
        except Exception as primary_err:  # noqa: BLE001
            err = _classify(primary_err)
            # 1) rate-limited key -> try the next configured key (same model).
            if isinstance(primary_err, gexc.ResourceExhausted) and _rotate_key():
                continue
            # 1b) capacity blip (503 "high demand") -> one quick retry. The SDK
            #     retry is off, so this is the only self-heal before we surface
            #     a friendly "busy" error (and the router cools this provider).
            if isinstance(primary_err, _CAPACITY_ERRORS) and capacity_tries < _CAPACITY_RETRIES:
                capacity_tries += 1
                await asyncio.sleep(_CAPACITY_BACKOFF)
                continue
            # 2) model exhausted/missing -> retry once on the fallback model.
            fallback = settings.gemini_fallback_model
            if not tried_fallback and fallback and _is_model_unavailable(primary_err):
                tried_fallback = True
                try:
                    if system:
                        return await asyncio.to_thread(
                            call, _get_model(fallback, system_instruction=system)
                        )
                    return await asyncio.to_thread(call, _get_model(fallback))
                except Exception as fallback_err:  # noqa: BLE001
                    raise _classify(fallback_err) from fallback_err
            raise err from primary_err


def _build_parts(req: AIRequest) -> list:
    parts: list = []
    if req.prompt:
        parts.append(req.prompt)
    if req.image:
        parts.append({"mime_type": req.mime_type, "data": req.image})
    if not parts:
        parts.append(req.prompt or "Respond.")
    return parts


async def _generate(parts, timeout: int = TIMEOUT_DEFAULT, system: Optional[str] = None) -> str:
    """Call Gemini with a hard timeout, off the event loop. Returns raw text."""
    if not settings.gemini_configured:
        raise AIServiceError(
            "Gemini API key not configured. Set GEMINI_API_KEY in the server environment.", status_code=500
        )

    def _call(model):
        return model.generate_content(
            parts,
            request_options={"timeout": timeout, "retry": None},
        )

    response = await _call_with_model_fallback(_call, system=system)
    return _response_text(response)


def _response_text(response) -> str:
    try:
        text = response.text
    except ValueError:
        text = None
    if not text or not text.strip():
        block = getattr(getattr(response, "prompt_feedback", None), "block_reason", None)
        if block:
            raise AIServiceError(
                "The AI refused this request (safety filter). Please try different content."
            )
        raise AIServiceError("The AI returned an empty response. Please try again.")
    return text


async def complete(req: AIRequest) -> str:
    """Synchronous completion for one AIRequest."""
    if not settings.gemini_configured:
        raise AIServiceError(
            "Gemini API key not configured. Set GEMINI_API_KEY in the server environment.", status_code=500
        )
    if req.history:
        # Multi-turn chat: keep the persona in system_instruction and the
        # prior turns as real chat history (same behaviour as before, where
        # the system context was folded into the first message).
        system = req.system or None
        history = [
            {
                "role": "user" if m.get("role") == "user" else "model",
                "parts": [m.get("content", "")],
            }
            for m in req.history[-20:]
        ]

        def _send(model):
            chat = model.start_chat(history=history)
            return chat.send_message(
                _build_parts(req),
                request_options={"timeout": req.timeout, "retry": None},
            )

        response = await _call_with_model_fallback(_send, system=system)
        return _response_text(response)
    return await _generate(_build_parts(req), timeout=req.timeout, system=req.system or None)


async def stream(req: AIRequest):
    """Yield response chunks as they arrive (no history streaming)."""
    if not settings.gemini_configured:
        raise AIServiceError(
            "Gemini API key not configured. Set GEMINI_API_KEY in the server environment.", status_code=500
        )

    def _call(model):
        return model.generate_content(
            _build_parts(req),
            request_options={"timeout": req.timeout, "retry": None},
            stream=True,
        )

    response = await _call_with_model_fallback(_call, system=req.system or None)
    async for chunk in _iter_chunks(response):
        text = _chunk_text(chunk)
        if text:
            yield text


async def _iter_chunks(response):
    # generate_content(stream=True) returns a sync iterator; hop threads so a
    # slow token stream never blocks the event loop.
    def _next():
        try:
            return next(response)
        except StopIteration:
            return None

    while True:
        chunk = await asyncio.to_thread(_next)
        if chunk is None:
            break
        yield chunk


def _chunk_text(chunk) -> str:
    try:
        return chunk.text or ""
    except ValueError:
        return ""
