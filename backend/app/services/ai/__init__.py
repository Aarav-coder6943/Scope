"""Central AI service.

Routers import this module (`from app.services import ai`) and call the
feature functions; provider selection, fallback, key rotation, timeouts and
error classification happen underneath. Provider-specific code lives in
`app.services.ai.providers` and must never be imported by routers.
"""
from app.services.ai.errors import AIServiceError, GeminiServiceError
from app.services.ai.features import (
    analyze_chapter_image,
    analyze_class_audio,
    analyze_class_content,
    analyze_object_focus,
    analyze_psychometric_results,
    analyze_textbook_image,
    chat_with_context,
    stream_chat,
    clear_questions_cache,
    english_help,
    evaluate_mission,
    generate_affirmations,
    generate_game_challenge,
    generate_mission,
    generate_parent_report_narrative,
    generate_profile_recommendations,
    generate_psychometric_questions,
    generate_story,
    generate_study_plan,
    translate_text,
)

__all__ = [
    "AIServiceError",
    "GeminiServiceError",
    "analyze_chapter_image",
    "analyze_class_audio",
    "analyze_class_content",
    "analyze_object_focus",
    "analyze_psychometric_results",
    "analyze_textbook_image",
    "chat_with_context",
    "stream_chat",
    "clear_questions_cache",
    "english_help",
    "evaluate_mission",
    "generate_affirmations",
    "generate_game_challenge",
    "generate_mission",
    "generate_parent_report_narrative",
    "generate_profile_recommendations",
    "generate_psychometric_questions",
    "generate_story",
    "generate_study_plan",
    "translate_text",
]
