"""Security regression tests.

The SPA catch-all previously served backend/.env (and its Gemini key) for a
path-traversal request. These tests lock that down.
"""
import urllib.parse


def test_path_traversal_does_not_leak_secrets(client):
    for payload in ("/%2e%2e/backend/.env", "/../backend/.env", "/..%2fbackend/.env"):
        resp = client.get(payload)
        # Must never return the env file; SPA catch-all falls back to index.html
        # or a JSON 404, both of which are safe.
        body = resp.text
        assert "GEMINI_API_KEY" not in body, f"leaked via {payload}"
        assert "AQ." not in body, f"leaked key via {payload}"


def test_unknown_api_path_returns_json_404(client):
    resp = client.get("/api/definitely-not-a-route")
    assert resp.status_code == 404
    # JSON, not the SPA HTML.
    assert resp.headers["content-type"].startswith("application/json")
    assert resp.json()["detail"] == "Not found"


def test_frontend_still_served(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert "<html" in resp.text.lower()


def test_frontend_assets_served(client):
    # The redesign dropped the bundled Tailwind build in favour of a hand-written
    # design system; both real assets must still be served by the SPA catch-all.
    for asset in ("/assets/app.css", "/assets/app.js"):
        resp = client.get(asset)
        assert resp.status_code == 200, f"{asset} not served"
        assert len(resp.content) > 1000, f"{asset} looks empty"


def test_dotfile_paths_do_not_escape(client):
    resp = client.get("/" + urllib.parse.quote("../backend/.env"))
    assert "GEMINI_API_KEY" not in resp.text
