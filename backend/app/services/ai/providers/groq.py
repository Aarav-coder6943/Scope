"""Groq provider — OpenAI-compatible chat completions over HTTP.

Groq is an inference provider, not a model: the concrete model is chosen via
GROQ_MODEL (default: a production-tier model, see console.groq.com/docs/models).
The API key lives only in server-side configuration (backend/.env) and is never
logged, serialised or sent to the client.
"""
from __future__ import annotations

import base64
import json
from typing import Optional

import httpx

from app.config import settings
from app.services.ai.errors import (
    AIServiceError,
    GroqHTTPError,
    classify_groq_error,
)
from app.services.ai.providers.base import AIRequest

BASE_URL = "https://api.groq.com/openai/v1"


def _headers() -> dict:
    return {
        "Authorization": f"Bearer {settings.groq_api_key}",
        "Content-Type": "application/json",
    }


def _model_for(req: AIRequest) -> str:
    if req.image:
        return settings.groq_vision_model or settings.groq_model
    return settings.groq_model


def _content_for(req: AIRequest):
    """User content: text, or text + base64 image for vision tasks."""
    text = req.prompt or "Analyze the attached image."
    if not req.image:
        return text
    b64 = base64.b64encode(req.image).decode("ascii")
    return [
        {"type": "text", "text": text},
        {
            "type": "image_url",
            "image_url": {"url": f"data:{req.mime_type};base64,{b64}"},
        },
    ]


def build_payload(req: AIRequest, model: Optional[str] = None) -> dict:
    messages: list[dict] = []
    if req.system:
        messages.append({"role": "system", "content": req.system})
    for m in req.history[-20:]:
        role = "assistant" if m.get("role") == "assistant" else "user"
        content = m.get("content", "")
        if content:
            messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": _content_for(req)})

    payload: dict = {
        "model": model or _model_for(req),
        "messages": messages,
        "temperature": 0.4 if req.want_json else 0.7,
    }
    if req.want_json:
        # Our prompts all instruct "Return ONLY valid JSON"; json_object mode
        # guarantees a parseable object even when the model wraps it.
        payload["response_format"] = {"type": "json_object"}
    return payload


async def _post(client: httpx.AsyncClient, payload: dict) -> dict:
    try:
        resp = await client.post(
            f"{BASE_URL}/chat/completions",
            json=payload,
            headers=_headers(),
        )
    except httpx.HTTPError as exc:
        raise classify_groq_error(exc) from exc
    if resp.status_code != 200:
        # Never include the response body in user-facing errors: it can echo
        # request details. Log nothing here either (no key material).
        raise GroqHTTPError(resp.status_code, resp.text[:200])
    try:
        return resp.json()
    except (json.JSONDecodeError, ValueError) as exc:
        raise AIServiceError(
            "The AI returned an unreadable response. Please try again.",
            status_code=502,
            provider="groq",
        ) from exc


def _text_from(data: dict) -> str:
    try:
        text = data["choices"][0]["message"].get("content") or ""
    except (KeyError, IndexError, TypeError):
        text = ""
    if not text.strip():
        raise AIServiceError(
            "The AI returned an empty response. Please try again.",
            provider="groq",
        )
    return text


async def complete(req: AIRequest) -> str:
    if not settings.groq_configured:
        raise AIServiceError(
            "Groq API key not configured. Set GROQ_API_KEY in the server environment.",
            status_code=500,
            provider="groq", retryable=False,
        )
    payload = build_payload(req)
    timeout = httpx.Timeout(req.timeout, connect=10.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        try:
            data = await _post(client, payload)
        except GroqHTTPError as exc:
            # Model id retired/renamed -> retry once on the secondary model
            # (mirrors the Gemini fallback-model behaviour).
            if exc.status_code == 404 and payload["model"] != settings.groq_fallback_model:
                retry = build_payload(req, model=settings.groq_fallback_model)
                data = await _post(client, retry)
            else:
                raise classify_groq_error(exc) from exc
    return _text_from(data)


async def stream(req: AIRequest):
    """Yield completion deltas as they arrive over SSE."""
    if not settings.groq_configured:
        raise AIServiceError(
            "Groq API key not configured. Set GROQ_API_KEY in the server environment.",
            status_code=500,
            provider="groq", retryable=False,
        )
    payload = build_payload(req)
    payload["stream"] = True
    timeout = httpx.Timeout(req.timeout, connect=10.0)
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            async with client.stream(
                "POST",
                f"{BASE_URL}/chat/completions",
                json=payload,
                headers=_headers(),
            ) as resp:
                if resp.status_code != 200:
                    body = await resp.aread()
                    raise GroqHTTPError(resp.status_code, body[:200].decode("utf-8", "ignore"))
                async for line in resp.aiter_lines():
                    if not line or not line.startswith("data:"):
                        continue
                    data_str = line[5:].strip()
                    if data_str == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data_str)
                        delta = chunk["choices"][0]["delta"].get("content") or ""
                    except (json.JSONDecodeError, KeyError, IndexError, TypeError):
                        continue
                    if delta:
                        yield delta
    except httpx.HTTPError as exc:
        raise classify_groq_error(exc) from exc
