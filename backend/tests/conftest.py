"""Shared fixtures.

The test suite runs against an isolated temporary SQLite database and a mocked
Gemini layer, so it is hermetic, fast, and never consumes real AI quota.
"""
import os
import sys
import tempfile

# Configure an isolated DB + fake AI key BEFORE the app (and its module-level
# engine) is imported.
_TMPDIR = tempfile.mkdtemp(prefix="scope-test-")
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(_TMPDIR, "test.db")
os.environ["GEMINI_API_KEY"] = "test-key-not-real"
# Neutralise every other key that a developer may have put in backend/.env.
# Routing tests assert the "no provider configured" path, so a stray
# GEMINI_API_KEY_2 / GROQ_API_KEY in a local .env must not leak into them.
for _key_var in ("GEMINI_API_KEY_2", "GEMINI_API_KEY_3", "GROQ_API_KEY"):
    os.environ[_key_var] = ""

import pytest  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import Base, engine, SessionLocal  # noqa: E402  (E402: import after env)
from app.services import ai as ai_service  # noqa: E402


class _FakeResponse:
    """Stand-in for a google.generativeai GenerateContentResponse."""

    def __init__(self, text):
        self._text = text

    @property
    def text(self):
        return self._text


@pytest.fixture(scope="session", autouse=True)
def _create_schema():
    from app import models  # noqa: F401  (register tables on Base.metadata)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture(autouse=True)
def _clean_tables():
    """Truncate every table between tests for isolation."""
    from app import models  # noqa: F401

    tables = list(Base.metadata.sorted_tables)
    with engine.begin() as conn:
        for table in reversed(tables):
            conn.execute(table.delete())
    yield


@pytest.fixture(autouse=True)
def _reset_gemini(monkeypatch):
    """Replace every public Gemini call with a deterministic fake.

    Individual tests can override any of these via monkeypatch to simulate
    specific payloads or failures; by default nothing touches the network.
    """

    def _json(payload):
        async def _fake(*args, **kwargs):
            return payload

        return _fake

    async def _text(*args, **kwargs):
        # Parent-report AI narratives must exceed 40 chars to be accepted
        # (a deliberate quality guard in the router).
        return "Fake model output generated for testing purposes, long enough."

    async def _questions(*args, **kwargs):
        return {
            "questions": [
                {
                    "id": i,
                    "question": f"Question {i}?",
                    "options": [
                        {"text": "Option A", "weight": {}},
                        {"text": "Option B", "weight": {}},
                    ],
                }
                for i in range(1, 6)
            ]
        }

    monkeypatch.setattr(ai_service, "analyze_textbook_image", _json({
        "topic": "Photosynthesis", "subtopics": ["Light reactions"],
        "concepts": ["Chlorophyll"], "keywords": ["sunlight"], "difficulty": "medium",
    }))
    monkeypatch.setattr(ai_service, "analyze_object_focus", _json({
        "object_name": "Magnifying glass", "concepts": ["Refraction"],
        "explanations": ["It bends light"], "real_world_examples": ["Burning glass"],
    }))
    monkeypatch.setattr(ai_service, "analyze_chapter_image", _json({
        "title": "Chapter 1", "summary": "A summary", "key_points": ["Point 1"],
    }))
    monkeypatch.setattr(ai_service, "chat_with_context", _text)
    monkeypatch.setattr(ai_service, "translate_text", _text)
    monkeypatch.setattr(ai_service, "english_help", _text)
    monkeypatch.setattr(ai_service, "generate_story", _json({
        "title": "The tale", "story": "Once upon a time...", "concept": "Gravity",
    }))
    monkeypatch.setattr(ai_service, "generate_game_challenge", _json({
        "challenge": "Find the mass", "hints": ["Use a scale"], "game_type": "science_hunt",
    }))
    monkeypatch.setattr(ai_service, "generate_mission", _json({
        "title": "Kitchen mission", "description": "Observe dissolving",
        "concept": "Solubility", "xp_reward": 50,
    }))
    monkeypatch.setattr(ai_service, "evaluate_mission", _json({
        "score": 90, "feedback": "Great observation", "xp_awarded": 50,
    }))
    monkeypatch.setattr(ai_service, "analyze_class_content", _json({
        "summary": "Class summary", "key_points": ["K1"], "action_items": ["A1"],
    }))
    monkeypatch.setattr(ai_service, "generate_psychometric_questions", _questions)
    monkeypatch.setattr(ai_service, "analyze_psychometric_results", _json({
        "dominant_type": "Investigative", "secondary_traits": ["Realistic"],
        "confidence_score": 88, "reasoning": "Because reasons",
        "top_careers": [{"title": "Scientist", "fit_reason": "Curiosity"}],
        "skill_paths": ["Data analysis"], "learning_roadmap": ["Step 1"],
        "stream_recommendation": "Science (PCM)", "subject_recommendations": ["Physics"],
    }))
    monkeypatch.setattr(ai_service, "generate_study_plan", _json({
        "title": "Plan A", "daily_schedule": [{"block": "Morning", "activity": "Math"}],
        "weekly_focus": [{"day": "Mon", "focus": "Algebra"}], "tips": ["Sleep well"],
    }))
    monkeypatch.setattr(ai_service, "generate_profile_recommendations", _json({
        "competitions": [{"name": "Olympiad", "why": "Good fit", "when": "Nov"}],
        "entrance_exams": [{"name": "JEE", "purpose": "Engineering", "when_to_start": "Class 11"}],
        "university_goals": [{"path": "IIT", "note": "Top tier"}],
        "skill_bets": ["Coding"],
    }))
    monkeypatch.setattr(
        ai_service, "generate_parent_report_narrative", _text
    )
    monkeypatch.setattr(ai_service, "generate_affirmations", _json({
        "affirmations": ["I am capable", "Effort pays off"],
    }))
    # Ensure the questions cache never leaks between tests.
    ai_service.clear_questions_cache()
    yield
    ai_service.clear_questions_cache()


@pytest.fixture()
def client():
    """FastAPI TestClient bound to the app with the isolated DB."""
    from fastapi.testclient import TestClient
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def session_id(client):
    resp = client.post("/api/session", json={
        "student_name": "Test Student",
        "student_class": 10,
        "location": "New Delhi",
        "curriculum": "cbse",
        "nickname": "Tester",
    })
    assert resp.status_code == 200, resp.text
    return resp.json()["id"]


@pytest.fixture()
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
