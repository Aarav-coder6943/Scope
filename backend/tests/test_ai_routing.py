"""Central AI router tests: task tables, forced providers, fallback, cooldown,
Groq error classification (mocked HTTP), Gemini key rotation, health reporting
and key-leak assertions.

Nothing here touches the network: Groq calls are mocked at the httpx layer and
Gemini at the model layer. No real keys are ever used.
"""
import asyncio
import time

import pytest

from app.config import settings
from app.services.ai import router
from app.services.ai.errors import AIServiceError, GroqHTTPError
from app.services.ai.providers.base import AIRequest


@pytest.fixture(autouse=True)
def _clean_routing_state(monkeypatch):
    """Both providers appear configured; routing state starts fresh."""
    monkeypatch.setattr(settings, "gemini_api_key", "fake-gemini-key-not-real")
    monkeypatch.setattr(settings, "groq_api_key", "fake-groq-key-not-real")
    monkeypatch.setattr(settings, "ai_primary_provider", "auto")
    monkeypatch.setattr(settings, "ai_fallback_provider", "auto")
    router.clear_cooldowns()
    yield
    router.clear_cooldowns()


# ---------------- task tables / deterministic routing ----------------

def test_auto_routing_is_deterministic_and_matches_task_tables():
    for task in sorted(router.GROQ_FIRST):
        assert router.route(task) == ("groq", "gemini"), task
        assert router.route(task) == ("groq", "gemini"), task  # same twice
    for task in sorted(router.GEMINI_FIRST):
        assert router.route(task) == ("gemini", "groq"), task
        assert router.route(task) == ("gemini", "groq"), task


def test_task_tables_are_disjoint_and_cover_known_tasks():
    assert not (router.GROQ_FIRST & router.GEMINI_FIRST)
    # Every task the feature layer can emit must be classified somewhere
    # (unknown tasks default to Gemini, but explicit coverage is asserted).
    known = {
        "chat", "translate", "english", "affirmations", "parent_narrative",
        "story", "game", "mission_generate", "class_content",
        "vision_textbook", "vision_chapter", "class_audio",
        "psychometric_questions", "psychometric_analysis", "study_plan",
        "profile_recommendations", "mission_evaluate", "object_focus",
    }
    assert known == (router.GROQ_FIRST | router.GEMINI_FIRST)


def test_forced_primary_overrides_task_table(monkeypatch):
    monkeypatch.setattr(settings, "ai_primary_provider", "groq")
    assert router.route("vision_textbook") == ("groq", "gemini")
    monkeypatch.setattr(settings, "ai_primary_provider", "gemini")
    assert router.route("chat") == ("gemini", "groq")


def test_fallback_none_disables_fallback(monkeypatch):
    monkeypatch.setattr(settings, "ai_fallback_provider", "none")
    assert router.route("chat") == ("groq", None)
    assert router.route("vision_textbook") == ("gemini", None)


def test_forced_fallback_equal_to_primary_is_dropped(monkeypatch):
    monkeypatch.setattr(settings, "ai_primary_provider", "groq")
    monkeypatch.setattr(settings, "ai_fallback_provider", "groq")
    assert router.route("chat") == ("groq", None)


def test_missing_primary_falls_back_to_configured_provider(monkeypatch):
    monkeypatch.setattr(settings, "groq_api_key", "")  # only Gemini left
    assert router.route("chat") == ("gemini", None)
    monkeypatch.setattr(settings, "gemini_api_key", "")
    monkeypatch.setattr(settings, "groq_api_key", "fake")
    assert router.route("vision_textbook") == ("groq", None)


def test_no_provider_configured_raises_friendly_error(monkeypatch):
    monkeypatch.setattr(settings, "gemini_api_key", "")
    monkeypatch.setattr(settings, "groq_api_key", "")
    with pytest.raises(AIServiceError) as ei:
        router.route("chat")
    assert ei.value.status_code == 500
    assert "GEMINI_API_KEY" in ei.value.user_message
    assert "GROQ_API_KEY" in ei.value.user_message


# ---------------- cooldown ----------------

def test_transient_failure_puts_primary_on_cooldown():
    err = AIServiceError("busy", transient=True)
    router._mark_cooldown("groq", err)
    # Chat would be groq-first; with groq cooling down it swaps to gemini.
    assert router.route("chat") == ("gemini", None)


def test_non_transient_failure_does_not_cooldown():
    err = AIServiceError("bad request", status_code=400, retryable=False)
    router._mark_cooldown("groq", err)
    assert router.route("chat") == ("groq", "gemini")


def test_cooldown_expires():
    router._cooldown_until["groq"] = time.monotonic() - 1
    assert router.route("chat") == ("groq", "gemini")


# ---------------- fallback behaviour in complete() ----------------

def _make_providers(monkeypatch, groq_behavior, gemini_behavior):
    """Install fake provider modules into the router table."""

    class _FakeProvider:
        def __init__(self, behavior):
            self.behavior = behavior
            self.calls = 0

        async def complete(self, req):
            self.calls += 1
            result = self.behavior(self.calls, req)
            if isinstance(result, Exception):
                raise result
            return result

    groq = _FakeProvider(groq_behavior)
    gemini = _FakeProvider(gemini_behavior)
    monkeypatch.setitem(router._PROVIDERS, "groq", groq)
    monkeypatch.setitem(router._PROVIDERS, "gemini", gemini)
    return groq, gemini


def test_complete_falls_back_on_retryable_primary_error(monkeypatch):
    transient = AIServiceError("busy", transient=True)
    groq, gemini = _make_providers(
        monkeypatch,
        lambda n, req: transient,
        lambda n, req: "gemini says hi",
    )
    out = asyncio.run(router.complete(AIRequest(task="chat", prompt="hi")))
    assert out == "gemini says hi"
    assert groq.calls == 1 and gemini.calls == 1
    # The failed primary is now cooling down for later requests.
    assert router._in_cooldown("groq")


def test_complete_does_not_fallback_on_non_retryable_error(monkeypatch):
    fatal = AIServiceError("bad request", status_code=400, retryable=False)
    groq, gemini = _make_providers(
        monkeypatch,
        lambda n, req: fatal,
        lambda n, req: "should never run",
    )
    with pytest.raises(AIServiceError) as ei:
        asyncio.run(router.complete(AIRequest(task="chat", prompt="hi")))
    assert ei.value.status_code == 400
    assert gemini.calls == 0


def test_complete_surfaces_fallback_error_when_both_fail(monkeypatch):
    groq, gemini = _make_providers(
        monkeypatch,
        lambda n, req: AIServiceError("primary down", transient=True),
        lambda n, req: AIServiceError("fallback down", status_code=502),
    )
    with pytest.raises(AIServiceError) as ei:
        asyncio.run(router.complete(AIRequest(task="chat", prompt="hi")))
    assert "fallback down" in ei.value.user_message
    assert ei.value.provider == "gemini"


def test_complete_success_does_not_touch_fallback(monkeypatch):
    groq, gemini = _make_providers(
        monkeypatch,
        lambda n, req: "fast answer",
        lambda n, req: "should never run",
    )
    out = asyncio.run(router.complete(AIRequest(task="chat", prompt="hi")))
    assert out == "fast answer"
    assert gemini.calls == 0


# ---------------- Groq error classification (no network) ----------------

def test_groq_http_errors_are_classified_friendly():
    from app.services.ai.errors import classify_groq_error

    cases = {
        401: ("GROQ_API_KEY", 500),
        403: ("GROQ_API_KEY", 500),
        429: ("busy", 503),
        400: ("rejected", 400),
        500: ("busy", 503),
        404: ("GROQ_MODEL", 503),
    }
    for status, (needle, code) in cases.items():
        err = classify_groq_error(GroqHTTPError(status, "raw body with secrets"))
        assert isinstance(err, AIServiceError), status
        assert needle in err.user_message, status
        assert err.status_code == code, status
        # Raw provider bodies must never reach the user.
        assert "raw body" not in err.user_message, status


def test_groq_timeout_and_connect_errors_are_classified():
    import httpx
    from app.services.ai.errors import classify_groq_error

    err = classify_groq_error(httpx.ReadTimeout("slow"))
    assert err.status_code == 504
    assert "too long" in err.user_message.lower()

    err = classify_groq_error(httpx.ConnectError("no route"))
    assert "network connection" in err.user_message.lower()


def test_groq_not_configured_error_is_not_retryable():
    from app.services.ai.providers import groq as groq_provider

    monkey_key = settings.groq_api_key
    try:
        settings.groq_api_key = ""
        with pytest.raises(AIServiceError) as ei:
            asyncio.run(groq_provider.complete(AIRequest(task="chat", prompt="hi")))
        assert ei.value.status_code == 500
        assert ei.value.retryable is False
        assert "GROQ_API_KEY" in ei.value.user_message
    finally:
        settings.groq_api_key = monkey_key


def test_groq_payload_shape_json_mode_and_history():
    from app.services.ai.providers import groq as groq_provider

    req = AIRequest(
        task="chat",
        system="You are a tutor.",
        prompt="Q?",
        history=[
            {"role": "user", "content": "earlier question"},
            {"role": "assistant", "content": "earlier answer"},
        ],
        want_json=True,
    )
    payload = groq_provider.build_payload(req)
    assert payload["model"] == settings.groq_model
    assert payload["response_format"] == {"type": "json_object"}
    roles = [m["role"] for m in payload["messages"]]
    assert roles == ["system", "user", "assistant", "user"]
    assert payload["messages"][0]["content"] == "You are a tutor."


def test_groq_vision_payload_uses_data_uri():
    from app.services.ai.providers import groq as groq_provider

    req = AIRequest(
        task="vision_textbook", prompt="Describe",
        image=b"\x89PNGfake", mime_type="image/png",
    )
    payload = groq_provider.build_payload(req)
    assert payload["model"] == settings.groq_vision_model
    content = payload["messages"][-1]["content"]
    assert isinstance(content, list)
    image_part = content[1]
    assert image_part["image_url"]["url"].startswith("data:image/png;base64,")


def test_groq_404_retries_once_on_fallback_model(monkeypatch):
    """A retired model id (404) is retried once on GROQ_FALLBACK_MODEL."""
    from app.services.ai.providers import groq as groq_provider

    attempts = []

    async def _fake_post(client, payload):
        attempts.append(payload["model"])
        if len(attempts) == 1:
            raise GroqHTTPError(404, "model not found")
        return {"choices": [{"message": {"content": "recovered"}}]}

    monkeypatch.setattr(groq_provider, "_post", _fake_post)
    out = asyncio.run(groq_provider.complete(AIRequest(task="chat", prompt="hi")))
    assert out == "recovered"
    assert attempts == [settings.groq_model, settings.groq_fallback_model]


def test_groq_error_body_never_leaks_key(monkeypatch):
    """Provider errors and payloads never embed the configured key."""
    from app.services.ai.errors import classify_groq_error

    key = settings.groq_api_key
    err = classify_groq_error(GroqHTTPError(500, f"echo {key}"))
    assert key not in err.user_message
    assert key not in str(err)


# ---------------- Gemini key rotation ladder ----------------

def test_gemini_key_rotation_ladder(monkeypatch):
    """Rate-limited key -> next key -> fallback model (max 3 attempts)."""
    import google.api_core.exceptions as gexc
    from app.services.ai.providers import gemini as gemini_provider

    monkeypatch.setattr(settings, "gemini_api_key", "key-one")
    monkeypatch.setattr(settings, "gemini_api_key_2", "key-two")
    monkeypatch.setattr(settings, "gemini_api_key_3", "")
    gemini_provider.reset_key_rotation()

    tried = []

    class _Resp:
        text = "answer after rotation"

    def _fake_get_model(model_name=None, system_instruction=None):
        name = model_name or settings.gemini_model
        tried.append((gemini_provider._key_state["idx"], name))
        if len(tried) < 3:
            raise gexc.ResourceExhausted("quota")
        return _FakeModel(name, text="answer after rotation")

    monkeypatch.setattr(gemini_provider, "_get_model", _fake_get_model)
    try:
        out = asyncio.run(gemini_provider._generate("prompt"))
        assert out == "answer after rotation"
        # attempt 1: key 0 + primary model, attempt 2: key 1 + primary model,
        # attempt 3: key 1 + fallback model.
        assert tried == [
            (0, settings.gemini_model),
            (1, settings.gemini_model),
            (1, settings.gemini_fallback_model),
        ]
    finally:
        gemini_provider.reset_key_rotation()


def test_key_rotation_stops_at_last_key(monkeypatch):
    from app.services.ai.providers import gemini as gemini_provider

    monkeypatch.setattr(settings, "gemini_api_key", "key-one")
    monkeypatch.setattr(settings, "gemini_api_key_2", "")
    monkeypatch.setattr(settings, "gemini_api_key_3", "")
    gemini_provider.reset_key_rotation()
    try:
        assert gemini_provider._rotate_key() is False
        assert gemini_provider._key_state["idx"] == 0
    finally:
        gemini_provider.reset_key_rotation()


class _FakeModel:
    def __init__(self, name, error=None, text=""):
        self.name = name
        self._error = error
        self._text = text

    def generate_content(self, parts, request_options=None):
        if self._error:
            raise self._error

        class _R:
            pass

        r = _R()
        r.text = self._text
        return r


# ---------------- health endpoint ----------------

def test_health_reports_providers_without_leaking_keys(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    # Mirror the actual configuration (conftest always sets GEMINI_API_KEY;
    # GROQ_API_KEY may or may not be present in a developer's .env).
    assert body["gemini_configured"] == settings.gemini_configured
    assert body["groq_configured"] == settings.groq_configured
    assert body["ai_configured"] is True
    assert body["primary_provider"] == "auto"
    assert body["fallback_provider"] == "auto"
    # No key material of any kind in the response.
    text = resp.text
    for key in settings.gemini_keys + ([settings.groq_api_key] if settings.groq_api_key else []):
        assert key not in text
    assert "AQ." not in text  # Gemini key prefix


def test_ai_layer_module_exposes_only_feature_api():
    """Routers can only reach AI through the feature facade."""
    import app.services.ai as ai

    for name in ai.__all__:
        assert hasattr(ai, name), name
    # Provider modules are not part of the public surface.
    assert not hasattr(ai, "router") or "router" not in ai.__all__
    for banned in ("groq", "gemini_provider", "_post", "_headers"):
        assert banned not in ai.__all__


# ---------------- fail-fast on capacity errors ----------------

def test_gemini_disables_sdk_retry(monkeypatch):
    """The SDK retry must be off so a fast 503 is not masked as a 58s timeout.

    google-api-core's internal retry silently consumes the whole request
    budget; a 503 "high demand" then surfaces as DEADLINE_EXCEEDED and the
    user is told "took too long" instead of "busy".
    """
    from app.services.ai.providers import gemini as gemini_provider

    seen = []

    class _Resp:
        text = "ok"

    class _Model:
        def generate_content(self, parts, request_options=None, stream=False):
            seen.append(request_options)
            return _Resp()

    monkeypatch.setattr(gemini_provider, "_get_model", lambda *a, **k: _Model())
    out = asyncio.run(gemini_provider._generate("prompt"))

    assert out == "ok"
    assert len(seen) == 1
    assert seen[0]["retry"] is None
    assert "timeout" in seen[0]


def test_gemini_retries_capacity_blip_once(monkeypatch):
    """A single 503 is retried once in-process, then succeeds."""
    import google.api_core.exceptions as gexc
    from app.services.ai.providers import gemini as gemini_provider

    monkeypatch.setattr(gemini_provider, "_CAPACITY_BACKOFF", 0)
    calls = {"n": 0}

    class _Resp:
        text = "recovered"

    class _Model:
        def generate_content(self, parts, request_options=None, stream=False):
            calls["n"] += 1
            if calls["n"] == 1:
                raise gexc.ServiceUnavailable("high demand")
            return _Resp()

    monkeypatch.setattr(gemini_provider, "_get_model", lambda *a, **k: _Model())
    out = asyncio.run(gemini_provider._generate("prompt"))

    assert out == "recovered"
    assert calls["n"] == 2


def test_gemini_capacity_retry_is_bounded(monkeypatch):
    """Persistent 503 fails fast with a friendly 'busy' error, not a timeout."""
    import google.api_core.exceptions as gexc
    from app.services.ai.errors import AIServiceError
    from app.services.ai.providers import gemini as gemini_provider

    monkeypatch.setattr(gemini_provider, "_CAPACITY_BACKOFF", 0)
    calls = {"n": 0}

    class _Model:
        def generate_content(self, parts, request_options=None, stream=False):
            calls["n"] += 1
            raise gexc.ServiceUnavailable("high demand")

    monkeypatch.setattr(gemini_provider, "_get_model", lambda *a, **k: _Model())
    with pytest.raises(AIServiceError) as ei:
        asyncio.run(gemini_provider._generate("prompt"))

    # One initial attempt + one bounded retry, then a friendly error.
    assert calls["n"] == 2
    assert ei.value.transient is True
    assert "busy" in ei.value.user_message.lower()
    assert "took too long" not in ei.value.user_message.lower()
