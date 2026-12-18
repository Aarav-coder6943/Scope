"""Provider-agnostic AI request/response types.

Features build one AIRequest; the router picks a provider; each provider
converts the request into its own wire format. Nothing provider-specific
leaks into routers or feature code.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class AIRequest:
    # Routing key — see router.ROUTE table.
    task: str
    # System/persona prompt (Gemini system_instruction / Groq system message).
    system: str = ""
    # User message. May be empty for pure image prompts.
    prompt: str = ""
    # Prior conversation turns: [{"role": "user"|"assistant", "content": str}]
    history: list = field(default_factory=list)
    # Optional image payload (vision tasks).
    image: Optional[bytes] = None
    mime_type: str = "image/jpeg"
    # Ask the model for a JSON object payload.
    want_json: bool = False
    # Per-request timeout in seconds.
    timeout: int = 60
