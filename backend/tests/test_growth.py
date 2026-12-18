"""Tests for the six rescued features (growth router).

Covers: Study Plans, Knowledge Hub, Wellness, Profile Builder,
Parent Reports, Teacher Dashboard. Curated endpoints are quota-free; the
AI-backed ones use the Gemini mock from conftest.
"""
from app import content


# ---------------- Study Plans ----------------

def test_study_plan_requires_goal(client, session_id):
    resp = client.post("/api/growth/study-plan", json={
        "session_id": session_id, "goal": "   ", "hours_per_day": 2,
    })
    assert resp.status_code == 400


def test_study_plan_happy_path(client, session_id, db_session):
    from app import models

    resp = client.post("/api/growth/study-plan", json={
        "session_id": session_id, "goal": "Score 85% in Science", "hours_per_day": 3,
    })
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["goal"] == "Score 85% in Science"
    assert body["hours_per_day"] == 3
    assert body["daily_schedule"], "plan should include a daily schedule"
    assert body["created_at"]

    # Persisted and listed back.
    listed = client.get(f"/api/growth/study-plans/{session_id}").json()
    assert any(p["id"] == body["id"] for p in listed)

    # XP awarded.
    xp = db_session.query(models.UserSession).filter(
        models.UserSession.id == session_id).first().xp
    assert xp >= 10


def test_study_plan_hours_clamped(client, session_id):
    resp = client.post("/api/growth/study-plan", json={
        "session_id": session_id, "goal": "Revise maths", "hours_per_day": 999,
    })
    assert resp.status_code == 200, resp.text
    assert resp.json()["hours_per_day"] <= 8


def test_study_plan_unknown_session_404(client):
    resp = client.post("/api/growth/study-plan", json={
        "session_id": "nope", "goal": "Anything",
    })
    assert resp.status_code == 404


def test_empty_study_plans_list(client, session_id):
    resp = client.get(f"/api/growth/study-plans/{session_id}")
    assert resp.status_code == 200
    assert resp.json() == []


# ---------------- Knowledge Hub (curated, quota-free) ----------------

def test_resources_are_curated(client):
    resp = client.get("/api/growth/resources")
    assert resp.status_code == 200
    items = resp.json()
    assert len(items) == len(content.RESOURCES) == 6
    # Every article must have real, non-placeholder content.
    for item in items:
        assert item.get("title")
        assert item.get("body")
        assert "lorem" not in item["title"].lower()


# ---------------- Wellness (curated, quota-free) ----------------

def test_wellness_returns_curated_content(client):
    resp = client.get("/api/growth/wellness")
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["stress_tips"]) == len(content.STRESS_TIPS)
    assert set(body["breathing_exercise"].keys()) == {"name", "steps", "cycles", "note"}
    assert body["breathing_exercise"]["steps"]


def test_affirmations_fall_back_to_curated(client, session_id, monkeypatch):
    """When the AI is unavailable, affirmations come from the curated set."""
    from app.services import ai

    async def _boom(*a, **k):
        raise RuntimeError("AI down")

    monkeypatch.setattr(ai, "generate_affirmations", _boom)
    resp = client.post("/api/growth/affirmations", json={
        "session_id": session_id, "focus": "confidence",
    })
    assert resp.status_code == 200
    body = resp.json()
    assert body["source"] == "curated"
    assert body["affirmations"] == content.FALLBACK_AFFIRMATIONS


def test_affirmations_use_ai_when_available(client, session_id):
    resp = client.post("/api/growth/affirmations", json={
        "session_id": session_id, "focus": "confidence",
    })
    assert resp.status_code == 200
    assert resp.json()["source"] == "ai"


# ---------------- Profile Builder ----------------

def test_profile_requires_interest_or_goal(client, session_id):
    resp = client.post("/api/growth/profile", json={
        "session_id": session_id, "interests": [], "goals": [],
    })
    assert resp.status_code == 400


def test_profile_happy_path(client, session_id, db_session):
    from app import models

    resp = client.post("/api/growth/profile", json={
        "session_id": session_id,
        "interests": ["robotics", "biology"],
        "goals": ["engineering"],
        "use_psychometric": True,
    })
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["interests"] == ["robotics", "biology"]
    assert body["competitions"], "should include competition recommendations"
    assert body["entrance_exams"], "should include entrance exam recommendations"
    assert body["created_at"]

    # Latest profile is retrievable.
    latest = client.get(f"/api/growth/profile/{session_id}").json()
    assert latest["id"] == body["id"]

    xp = db_session.query(models.UserSession).filter(
        models.UserSession.id == session_id).first().xp
    assert xp >= 15


def test_latest_profile_empty(client, session_id):
    resp = client.get(f"/api/growth/profile/{session_id}")
    assert resp.status_code == 200
    assert resp.json() == {"id": None}


# ---------------- Parent Reports ----------------

def test_parent_report_uses_template_when_ai_fails(client, session_id, monkeypatch):
    from app.services import ai

    async def _boom(*a, **k):
        raise RuntimeError("AI down")

    monkeypatch.setattr(ai, "generate_parent_report_narrative", _boom)
    resp = client.post(f"/api/growth/parent-report/{session_id}")
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["source"] == "template"
    assert len(body["narrative"]) > 40
    # Stats reflect real (empty) activity, nothing invented.
    assert body["stats"]["textbook_scans"] == 0


def test_parent_report_counts_login_day_as_active(client, session_id):
    """A login with no other activity still counts as one active day."""
    body = client.post(f"/api/growth/parent-report/{session_id}").json()
    assert body["stats"]["days_active"] >= 1


def test_parent_report_uses_ai_when_available(client, session_id):
    resp = client.post(f"/api/growth/parent-report/{session_id}")
    assert resp.status_code == 200
    assert resp.json()["source"] == "ai"


def test_parent_report_reflects_real_activity(client, session_id, db_session):
    from app import models

    db_session.add(models.TextbookScan(
        session_id=session_id, topic="Photosynthesis", concepts='["Chlorophyll"]'))
    db_session.add(models.Mission(
        session_id=session_id, title="Kitchen mission", description="d",
        concept="Solubility", status="completed"))
    db_session.commit()

    body = client.post(f"/api/growth/parent-report/{session_id}").json()
    stats = body["stats"]
    assert stats["textbook_scans"] == 1
    assert stats["missions_completed"] == 1
    assert stats["topics_studied"] == ["Photosynthesis"]


def test_parent_report_get_returns_stored(client, session_id):
    posted = client.post(f"/api/growth/parent-report/{session_id}").json()
    got = client.get(f"/api/growth/parent-report/{session_id}").json()
    assert got["id"] == posted["id"]
    assert got["source"] == "stored"


def test_latest_parent_report_empty(client, session_id):
    resp = client.get(f"/api/growth/parent-report/{session_id}")
    assert resp.status_code == 200
    assert resp.json() == {"id": None}


# ---------------- Teacher Dashboard ----------------

def test_teacher_overview_aggregates_real_data(client, session_id, db_session):
    from app import models

    # Seed a couple of scans so aggregates are non-trivial.
    for topic in ("Photosynthesis", "Photosynthesis", "Gravity"):
        db_session.add(models.TextbookScan(
            session_id=session_id, topic=topic, concepts='[]'))
    db_session.commit()

    resp = client.get("/api/growth/teacher-overview")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_students"] >= 1
    assert body["total_xp_earned"] >= 0
    assert "class_distribution" in body
    assert "curriculum_distribution" in body
    # Top topics are ordered by scan count descending, junk topics filtered out.
    topics = [t["topic"] for t in body["top_topics"]]
    assert "Photosynthesis" in topics
    if body["top_topics"]:
        counts = [t["scans"] for t in body["top_topics"]]
        assert counts == sorted(counts, reverse=True)


def test_teacher_overview_filters_junk_topics(client, session_id, db_session):
    from app import models

    db_session.add(models.TextbookScan(
        session_id=session_id, topic="Unknown Topic", concepts='[]'))
    db_session.add(models.TextbookScan(
        session_id=session_id, topic="  n/a  ", concepts='[]'))
    db_session.commit()

    body = client.get("/api/growth/teacher-overview").json()
    topics = [t["topic"].lower() for t in body["top_topics"]]
    assert "unknown topic" not in topics
    assert "n/a" not in topics
