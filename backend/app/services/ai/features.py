"""Public AI features — the only AI entry points used by routers.

Each function builds a provider-agnostic AIRequest with an explicit routing
task, runs it through the central router (see router.py) and validates the
result. Provider selection, fallback, key rotation and timeouts all happen
below this layer.
"""
from __future__ import annotations

import json
import time
from typing import Optional

from app.prompts.system_prompts import (
    TEXTBOOK_ANALYSIS_PROMPT,
    OBJECT_FOCUS_PROMPT,
    MISSION_GENERATION_PROMPT,
    STORY_GENERATION_PROMPT,
    GAME_CHALLENGE_PROMPT,
    CLASS_SUMMARY_PROMPT,
    CHAPTER_SUMMARY_PROMPT,
    MISSION_EVALUATION_PROMPT,
    PSYCHOMETRIC_QUESTIONS_PROMPT,
    PSYCHOMETRIC_ANALYSIS_PROMPT,
    STUDY_PLAN_PROMPT,
    PROFILE_RECOMMENDATIONS_PROMPT,
    PARENT_REPORT_PROMPT,
    AFFIRMATIONS_PROMPT,
    build_chat_system_prompt,
)
from app.services.ai import router
from app.services.ai.errors import AIServiceError
from app.services.ai.parsing import extract_json, ensure_dict
from app.services.ai.providers.base import AIRequest
from app.services.ai.providers.gemini import (
    TIMEOUT_DEFAULT,
    TIMEOUT_VISION,
    TIMEOUT_LONG,
)


async def _text(req: AIRequest) -> str:
    return await router.complete(req)


async def _json(req: AIRequest) -> dict:
    req.want_json = True
    return ensure_dict(extract_json(await router.complete(req)))


# ---------- public AI features ----------

async def analyze_textbook_image(image_bytes: bytes, mime_type: str = "image/jpeg") -> dict:
    return await _json(AIRequest(
        task="vision_textbook",
        prompt=TEXTBOOK_ANALYSIS_PROMPT,
        image=image_bytes,
        mime_type=mime_type,
        timeout=TIMEOUT_VISION,
    ))


async def analyze_object_focus(object_name: str, learning_context: str = "") -> dict:
    prompt = OBJECT_FOCUS_PROMPT.format(
        object_name=object_name,
        learning_context=learning_context,
    )
    return await _json(AIRequest(task="object_focus", prompt=prompt))


async def chat_with_context(
    message: str,
    mode: str,
    context: dict,
    history: list[dict],
) -> str:
    system_prompt = build_chat_system_prompt(mode, context)
    return await _text(AIRequest(
        task="chat",
        system=system_prompt,
        prompt=message,
        history=history,
        timeout=TIMEOUT_DEFAULT,
    ))


async def stream_chat(
    message: str,
    mode: str,
    context: dict,
    history: list[dict],
):
    """Yield the tutor's reply in chunks as the model produces them."""
    system_prompt = build_chat_system_prompt(mode, context)
    async for chunk in router.stream(AIRequest(
        task="chat",
        system=system_prompt,
        prompt=message,
        history=history,
        timeout=TIMEOUT_DEFAULT,
    )):
        yield chunk


async def generate_mission(concept: str, difficulty: str = "intermediate") -> dict:
    prompt = MISSION_GENERATION_PROMPT.format(concept=concept, difficulty=difficulty)
    return await _json(AIRequest(task="mission_generate", prompt=prompt))


async def generate_story(concept: str) -> dict:
    prompt = STORY_GENERATION_PROMPT.format(concept=concept)
    return await _json(AIRequest(task="story", prompt=prompt))


async def generate_game_challenge(
    game_type: str, concept: str, difficulty: str = "intermediate"
) -> dict:
    prompt = GAME_CHALLENGE_PROMPT.format(
        game_type=game_type, concept=concept, difficulty=difficulty
    )
    return await _json(AIRequest(task="game", prompt=prompt))


async def analyze_class_content(content: str) -> dict:
    return await _json(AIRequest(
        task="class_content",
        prompt=CLASS_SUMMARY_PROMPT + "\n\n" + content,
        timeout=TIMEOUT_LONG,
    ))


async def analyze_class_audio(audio_bytes: bytes, mime_type: str) -> dict:
    return await _json(AIRequest(
        task="class_audio",
        prompt=CLASS_SUMMARY_PROMPT
        + "\n\nTranscribe and analyze this audio lecture recording.",
        image=audio_bytes,
        mime_type=mime_type,
        timeout=TIMEOUT_LONG,
    ))


async def analyze_chapter_image(image_bytes: bytes, mime_type: str = "image/jpeg") -> dict:
    return await _json(AIRequest(
        task="vision_chapter",
        prompt=CHAPTER_SUMMARY_PROMPT,
        image=image_bytes,
        mime_type=mime_type,
        timeout=TIMEOUT_VISION,
    ))


async def evaluate_mission(
    mission_title: str,
    mission_description: str,
    concept: str,
    notes: str,
    image_bytes: Optional[bytes] = None,
    mime_type: str = "image/jpeg",
) -> dict:
    prompt = MISSION_EVALUATION_PROMPT.format(
        mission_title=mission_title,
        mission_description=mission_description,
        concept=concept,
        notes=notes or "No notes provided",
    )
    return await _json(AIRequest(
        task="mission_evaluate",
        prompt=prompt,
        image=image_bytes,
        mime_type=mime_type,
        timeout=TIMEOUT_VISION if image_bytes else TIMEOUT_DEFAULT,
    ))


async def translate_text(text: str, target_language: str) -> str:
    lang_map = {"hindi": "Hindi", "punjabi": "Punjabi", "english": "English"}
    lang = lang_map.get(target_language.lower(), target_language)
    prompt = (
        f"Translate the following educational science text to {lang}. "
        f"Maintain scientific accuracy and use age-appropriate language.\n\n{text}"
    )
    return await _text(AIRequest(task="translate", prompt=prompt))


# Psychometric questions are generic and expensive to generate (25 questions),
# so cache them in memory for the lifetime of the process.
_QUESTIONS_CACHE: dict = {"data": None, "ts": 0.0}
QUESTIONS_CACHE_TTL = 60 * 60 * 12  # 12 hours


def clear_questions_cache():
    _QUESTIONS_CACHE["data"] = None
    _QUESTIONS_CACHE["ts"] = 0.0


async def generate_psychometric_questions(force: bool = False) -> dict:
    if (
        not force
        and _QUESTIONS_CACHE["data"]
        and time.time() - _QUESTIONS_CACHE["ts"] < QUESTIONS_CACHE_TTL
    ):
        return _QUESTIONS_CACHE["data"]
    result = await _json(AIRequest(
        task="psychometric_questions",
        prompt=PSYCHOMETRIC_QUESTIONS_PROMPT,
        timeout=TIMEOUT_LONG,
    ))
    questions = result.get("questions")
    if not isinstance(questions, list) or not questions:
        raise AIServiceError(
            "Could not generate assessment questions. Please try again.", 502
        )
    _QUESTIONS_CACHE["data"] = result
    _QUESTIONS_CACHE["ts"] = time.time()
    return result


async def analyze_psychometric_results(answers: list[dict]) -> dict:
    prompt = PSYCHOMETRIC_ANALYSIS_PROMPT.format(answers=json.dumps(answers))
    return await _json(AIRequest(
        task="psychometric_analysis", prompt=prompt, timeout=TIMEOUT_LONG
    ))


async def english_help(text: str, help_type: str) -> str:
    prompts = {
        "explain": f"Explain these difficult words/phrases in simple English for a student:\n{text}",
        "simplify": f"Simplify this sentence for a grade 8 science student:\n{text}",
        "vocabulary": f"Build vocabulary around these science terms. Give definitions, examples, and memory tips:\n{text}",
        "practice": f"Create 3 practice sentences using these science terms:\n{text}",
        "pronunciation": f"Provide pronunciation guides (phonetic) for these words:\n{text}",
    }
    prompt = prompts.get(help_type, prompts["explain"])
    return await _text(AIRequest(task="english", prompt=prompt))


async def generate_study_plan(
    student_name: str,
    student_class: Optional[int],
    curriculum: Optional[str],
    current_topic: Optional[str],
    goal: str,
    hours_per_day: int,
) -> dict:
    prompt = STUDY_PLAN_PROMPT.format(
        student_name=student_name,
        student_class=student_class or "unknown",
        curriculum=curriculum or "unknown",
        current_topic=current_topic or "general revision",
        goal=goal,
        hours_per_day=hours_per_day,
    )
    return await _json(AIRequest(task="study_plan", prompt=prompt, timeout=TIMEOUT_LONG))


async def generate_profile_recommendations(profile_context: str) -> dict:
    return await _json(AIRequest(
        task="profile_recommendations",
        prompt=PROFILE_RECOMMENDATIONS_PROMPT.format(profile_context=profile_context),
        timeout=TIMEOUT_LONG,
    ))


async def generate_parent_report_narrative(report_context: str) -> str:
    return await _text(AIRequest(
        task="parent_narrative",
        prompt=PARENT_REPORT_PROMPT.format(report_context=report_context),
    ))


async def generate_affirmations(student_name: str, focus: str) -> list[str]:
    result = await _json(AIRequest(
        task="affirmations",
        prompt=AFFIRMATIONS_PROMPT.format(student_name=student_name, focus=focus),
    ))
    affirmations = result.get("affirmations")
    return (
        [a for a in affirmations if isinstance(a, str) and a.strip()]
        if isinstance(affirmations, list)
        else []
    )
