"""Session, progress, context and health endpoint tests."""


def test_health_reports_ai_configured(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["service"] == "Scope"
    # conftest sets a (fake) key, so the app reports AI as configured.
    assert body["gemini_configured"] is True


def test_create_session_returns_id_and_defaults(client):
    resp = client.post("/api/session", json={
        "student_name": "Aarav",
        "student_class": 10,
        "location": "New Delhi",
        "curriculum": "cbse",
        "nickname": "Ace Aarav",
    })
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["id"]
    assert body["student_name"] == "Aarav"
    # XP and streak start at zero.
    assert body.get("xp", 0) == 0


def test_get_session_roundtrip(client, session_id):
    resp = client.get(f"/api/session/{session_id}")
    assert resp.status_code == 200, resp.text
    assert resp.json()["id"] == session_id


def test_get_unknown_session_404(client):
    resp = client.get("/api/session/does-not-exist")
    assert resp.status_code == 404


def test_progress_reflects_xp_and_achievements(client, session_id, db_session):
    from app.services.context import award_xp, check_and_award_achievement

    award_xp(db_session, session_id, 120)
    check_and_award_achievement(
        db_session, session_id, "First Scan", "📷", "Scanned your first page"
    )

    resp = client.get(f"/api/session/{session_id}/progress")
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["xp"] == 120
    assert any(a["name"] == "First Scan" for a in body["achievements"])


def test_context_reflects_recent_activity(client, session_id, db_session):
    from app import models

    db_session.add(models.TextbookScan(
        session_id=session_id, topic="Photosynthesis",
        concepts='["Chlorophyll"]', keywords='["sunlight"]',
    ))
    db_session.commit()

    resp = client.get(f"/api/session/{session_id}/context")
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["current_topic"] == "Photosynthesis"
    assert "Chlorophyll" in body["textbook_concepts"]
