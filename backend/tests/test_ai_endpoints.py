"""Chat and learning endpoints (with Gemini mocked via conftest)."""
from io import BytesIO

import pytest


def test_chat_happy_path_awards_xp(client, session_id):
    resp = client.post("/api/chat", json={
        "session_id": session_id, "message": "Explain gravity", "mode": "inquiry",
    })
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["reply"]
    assert body["xp_earned"] == 10


def test_chat_persists_both_messages(client, session_id, db_session):
    from app import models

    client.post("/api/chat", json={
        "session_id": session_id, "message": "Hello", "mode": "inquiry",
    })
    count = db_session.query(models.ChatMessage).filter(
        models.ChatMessage.session_id == session_id
    ).count()
    # One user + one assistant message.
    assert count == 2


def test_chat_invalid_mode_falls_back_to_inquiry(client, session_id):
    resp = client.post("/api/chat", json={
        "session_id": session_id, "message": "Hi", "mode": "not-a-mode",
    })
    assert resp.status_code == 200
    assert resp.json()["mode"] == "inquiry"


def test_chat_empty_message_400(client, session_id):
    resp = client.post("/api/chat", json={
        "session_id": session_id, "message": "   ", "mode": "inquiry",
    })
    assert resp.status_code == 400


def test_chat_unknown_session_404(client):
    resp = client.post("/api/chat", json={
        "session_id": "nope", "message": "Hi", "mode": "inquiry",
    })
    assert resp.status_code == 404


def test_rate_limit_error_is_classified_with_friendly_message():
    """A ResourceExhausted from Gemini maps to a friendly 'AI busy' error.

    gemini provider._classify is the single choke-point Gemini calls funnel
    through. On the free tier a 429 surfaces to the user as a
    service-unavailable (503) with a human-readable "retry in ~30s" message
    rather than a raw provider error.
    """
    import google.api_core.exceptions as gexc
    from app.services.ai.errors import GeminiServiceError
    from app.services.ai.providers.gemini import _classify

    err = _classify(gexc.ResourceExhausted("quota"))
    assert isinstance(err, GeminiServiceError)
    assert err.status_code == 503
    assert "busy" in err.user_message.lower()
    assert "wait" in err.user_message.lower()


def test_transient_capacity_errors_are_classified_friendly():
    """503 high-demand and timeouts map to friendly retry messages.

    Regression: _classify referenced a non-existent gexc.DeadlineExhausted
    (real name is DeadlineExceeded), which raised AttributeError inside the
    classifier and turned a timeout into a 500 instead of a friendly message.
    """
    import google.api_core.exceptions as gexc
    from app.services.ai.errors import GeminiServiceError
    from app.services.ai.providers.gemini import _classify

    for exc in (gexc.ServiceUnavailable("high demand"),
                gexc.TooManyRequests("rate"),
                gexc.DeadlineExceeded("took too long"),
                TimeoutError("timed out")):
        err = _classify(exc)
        assert isinstance(err, GeminiServiceError), type(exc)
        assert "network connection" not in err.user_message.lower(), type(exc)
        assert err.status_code in (503, 504), type(exc)


def test_translate_and_english(client, session_id):
    resp = client.post("/api/chat", json={
        "session_id": session_id,
        "message": "Translate water to hindi",
        "mode": "translate",
    })
    assert resp.status_code == 200, resp.text

    resp = client.post("/api/chat", json={
        "session_id": session_id,
        "message": "Please pronounce photosynthesis",
        "mode": "english",
    })
    assert resp.status_code == 200, resp.text


def test_learning_translate_endpoint(client, session_id):
    resp = client.post("/api/learning/translate", json={
        "session_id": session_id, "text": "The cell is the unit of life",
        "target_language": "hindi",
    })
    assert resp.status_code == 200, resp.text
    assert resp.json()["translated"]


def test_learning_story_and_game(client, session_id):
    resp = client.post("/api/learning/story", json={
        "session_id": session_id, "concept": "Gravity",
    })
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["title"] and body["story"]

    resp = client.post("/api/learning/game", json={
        "session_id": session_id, "game_type": "science_hunt", "concept": "Mass",
    })
    assert resp.status_code == 200, resp.text
    assert resp.json()["challenge"]


def test_learning_english_pronunciation_mode(client, session_id):
    resp = client.post("/api/learning/english", json={
        "session_id": session_id, "text": "photosynthesis", "help_type": "pronunciation",
    })
    assert resp.status_code == 200, resp.text
    assert resp.json()["help_type"] == "pronunciation"


def test_scan_object(client, session_id):
    resp = client.post("/api/scan/object", json={
        "session_id": session_id, "object_name": "Magnifying glass",
    })
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["object_name"] == "Magnifying glass"
    assert body["concepts"]


def test_scan_textbook_with_image(client, session_id):
    # A tiny valid-enough JPEG payload; the model layer is mocked.
    resp = client.post(
        "/api/scan/textbook",
        data={"session_id": session_id},
        files={"file": ("page.jpg", BytesIO(b"\xff\xd8\xff\xe0fakejpeg"), "image/jpeg")},
    )
    assert resp.status_code == 200, resp.text
    assert resp.json()["topic"] == "Photosynthesis"


def test_class_summary_text(client, session_id):
    resp = client.post("/api/learning/class-summary", data={
        "session_id": session_id,
        "text": "Today we covered Newtons laws of motion.",
    })
    assert resp.status_code == 200, resp.text
    assert resp.json()["summary"]


def test_mission_generate_evaluate_flow(client, session_id):
    resp = client.post("/api/missions/generate", json={
        "session_id": session_id, "concept": "Solubility",
    })
    assert resp.status_code == 200, resp.text
    mission = resp.json()
    assert mission["xp_reward"] > 0

    # Completing without notes/photo is rejected (no fake completion).
    resp = client.post("/api/missions/evaluate", data={
        "session_id": session_id, "mission_id": mission["id"], "notes": "",
    })
    assert resp.status_code == 400

    resp = client.post("/api/missions/evaluate", data={
        "session_id": session_id, "mission_id": mission["id"],
        "notes": "I saw the salt dissolve in warm water.",
    })
    assert resp.status_code == 200, resp.text
    assert resp.json()["passed"] is True

    # Second completion of the same mission is blocked.
    resp = client.post("/api/missions/evaluate", data={
        "session_id": session_id, "mission_id": mission["id"], "notes": "Again",
    })
    assert resp.status_code == 409


def test_mission_xp_clamped_to_reward(client, session_id, monkeypatch):
    """A model trying to award absurd XP is clamped to the mission reward."""
    from app.services import ai

    async def _greedy(*a, **k):
        return {"passed": True, "feedback": "ok", "xp_earned": 999999, "badge": None}

    monkeypatch.setattr(ai, "evaluate_mission", _greedy)
    mission = client.post("/api/missions/generate", json={
        "session_id": session_id, "concept": "Force",
    }).json()

    resp = client.post("/api/missions/evaluate", data={
        "session_id": session_id, "mission_id": mission["id"], "notes": "done",
    })
    assert resp.status_code == 200
    assert resp.json()["xp_earned"] == mission["xp_reward"]


class _FakeGenAIResponse:
    def __init__(self, text):
        self.text = text


class _FakeModel:
    """Stands in for genai.GenerativeModel; optionally raises on generate."""

    def __init__(self, name, error=None, text="primary reply"):
        self.name = name
        self._error = error
        self._text = text

    def generate_content(self, parts, request_options=None):
        if self._error:
            raise self._error
        return _FakeGenAIResponse(self._text)


def test_model_fallback_engages_on_rate_limit(monkeypatch):
    """When the primary model is quota-exhausted, the fallback model is tried.

    Free-tier quota is tracked per model, so switching to a second real Gemini
    model (its own quota pool) keeps the feature alive during a demo. This is a
    genuine model switch, never a fake response.
    """
    import google.api_core.exceptions as gexc
    from app.services.ai.providers import gemini
    from app.config import settings

    tried = []

    def _fake_get_model(model_name=None, system_instruction=None):
        name = model_name or settings.gemini_model
        tried.append(name)
        if model_name is None:  # primary -> rate limited
            return _FakeModel(name, error=gexc.ResourceExhausted("quota"))
        return _FakeModel(name, text="fallback reply")

    monkeypatch.setattr(gemini, "_get_model", _fake_get_model)
    import asyncio
    out = asyncio.run(gemini._generate("prompt"))

    assert out == "fallback reply"
    assert tried[0] == settings.gemini_model
    assert tried[1] == settings.gemini_fallback_model


def test_no_fallback_on_success(monkeypatch):
    """A healthy primary model must be used directly (no extra calls)."""
    from app.services.ai.providers import gemini
    from app.config import settings

    tried = []

    def _fake_get_model(model_name=None, system_instruction=None):
        name = model_name or settings.gemini_model
        tried.append(name)
        return _FakeModel(name, text="primary reply")

    monkeypatch.setattr(gemini, "_get_model", _fake_get_model)
    import asyncio
    out = asyncio.run(gemini._generate("prompt"))

    assert out == "primary reply"
    assert tried == [settings.gemini_model]


def test_both_models_down_raises_friendly_error(monkeypatch):
    """If primary AND fallback are exhausted, the user sees a friendly 503."""
    import google.api_core.exceptions as gexc
    from app.services.ai.errors import GeminiServiceError
    from app.services.ai.providers import gemini
    from app.config import settings

    def _fake_get_model(model_name=None, system_instruction=None):
        name = model_name or settings.gemini_model
        return _FakeModel(name, error=gexc.ResourceExhausted("quota"))

    monkeypatch.setattr(gemini, "_get_model", _fake_get_model)
    import asyncio
    with pytest.raises(GeminiServiceError) as ei:
        asyncio.run(gemini._generate("prompt"))

    assert ei.value.status_code == 503
    assert "busy" in ei.value.user_message.lower()


def test_chat_stream_emits_deltas_and_saves_reply(client, session_id, db_session, monkeypatch):
    """The SSE chat endpoint streams real deltas and persists the final reply."""
    from app import models
    from app.services import ai

    async def _fake_stream(*args, **kwargs):
        for part in ("Hello ", "there, ", "explorer."):
            yield part

    monkeypatch.setattr(ai, "stream_chat", _fake_stream)

    with client.stream("POST", "/api/chat/stream", json={
        "session_id": session_id, "message": "Hi", "mode": "inquiry",
    }) as resp:
        assert resp.status_code == 200, resp.read()
        body = "".join(resp.iter_text())

    assert '"delta": "Hello "' in body
    assert '"done": true' in body
    saved = db_session.query(models.ChatMessage).filter(
        models.ChatMessage.session_id == session_id,
        models.ChatMessage.role == "assistant",
    ).all()
    assert len(saved) == 1
    assert saved[0].content == "Hello there, explorer."


def test_chat_stream_reports_provider_failure_as_safe_event(client, session_id, monkeypatch):
    """A provider failure mid-stream becomes an error event, not a traceback."""
    from app.services import ai
    from app.services.ai.errors import AIServiceError

    async def _failing_stream(*args, **kwargs):
        if False:  # pragma: no cover - makes this an async generator
            yield ""
        raise AIServiceError("The AI service is busy right now. Please try again.", 503)

    monkeypatch.setattr(ai, "stream_chat", _failing_stream)

    with client.stream("POST", "/api/chat/stream", json={
        "session_id": session_id, "message": "Hi", "mode": "inquiry",
    }) as resp:
        assert resp.status_code == 200
        body = "".join(resp.iter_text())

    assert '"error": "The AI service is busy right now. Please try again."' in body
