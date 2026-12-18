"""Defensive extraction of JSON objects from model output.

Model output is untrusted: prose wrappers, code fences, trailing commas and
single quotes are all common. Everything is parsed here, once.
"""
from __future__ import annotations

import json
import re

from app.services.ai.errors import AIServiceError


def extract_json(text: str) -> dict:
    text = text.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if fence_match:
        text = fence_match.group(1).strip()
    brace_match = re.search(r"\{[\s\S]*\}", text)
    if brace_match:
        candidate = brace_match.group()
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            pass
        try:
            candidate = re.sub(r",\s*([}\]])", r"\1", candidate)
            return json.loads(candidate)
        except json.JSONDecodeError:
            pass
        try:
            single_q = candidate.replace("'", '"')
            single_q = re.sub(r'(?<!\\)"', '"', single_q)
            single_q = re.sub(r'"\s*:\s*\'', '": "', single_q)
            single_q = re.sub(r"'\s*[,}]", '",', single_q)
            single_q = re.sub(r"'\s*:\s*", '": ', single_q)
            try:
                return json.loads(single_q)
            except json.JSONDecodeError:
                pass
        except Exception:
            pass
    try:
        return json.loads("{" + text + "}")
    except json.JSONDecodeError:
        pass
    raise AIServiceError(
        "The AI returned an unreadable response. Please try again.", status_code=502
    )


def ensure_dict(result) -> dict:
    if not isinstance(result, dict):
        raise AIServiceError(
            "The AI returned an unexpected format. Please try again.", 502
        )
    return result
