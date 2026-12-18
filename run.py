#!/usr/bin/env python3
"""Scope — cross-platform launcher.

Starts the FastAPI app (API + web UI) with no shell scripts, kiosk mode or
OS-specific paths, so the same project runs on Windows, macOS and Linux.

    python run.py                 start at http://localhost:8000
    python run.py --port 8080     use another port
    python run.py --host 0.0.0.0  expose on the local network
    python run.py --reload        auto-reload while editing
    python run.py --open          open the browser once the server is ready
"""
from __future__ import annotations

import argparse
import os
import shutil
import socket
import sys
import threading
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "backend"
FRONTEND_INDEX = ROOT / "frontend" / "index.html"


def fail(message: str) -> None:
    print(f"\n  {message}\n", file=sys.stderr)
    raise SystemExit(1)


def check_requirements() -> None:
    try:
        import fastapi  # noqa: F401
        import uvicorn  # noqa: F401
        import sqlalchemy  # noqa: F401
    except ImportError:
        fail(
            "Python dependencies are missing.\n"
            f"  Install them with:\n"
            f"    {Path(sys.executable).name} -m pip install -r backend/requirements.txt\n"
            "  (Use the project's virtualenv if you have one: "
            "backend/venv/Scripts/python on Windows, backend/venv/bin/python elsewhere.)"
        )


def ensure_env() -> None:
    env_file = BACKEND / ".env"
    example = BACKEND / ".env.example"
    if not env_file.exists() and example.exists():
        shutil.copyfile(example, env_file)
        print("  Created backend/.env from .env.example — add your API keys there.")


def wait_and_open(url: str, port: int) -> None:
    for _ in range(60):
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                webbrowser.open(url)
                return
        except OSError:
            time.sleep(0.5)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Scope web app.")
    # Hosting platforms provide PORT (and expect a public bind address);
    # local runs stay private on 127.0.0.1:8000 unless told otherwise.
    env_port = os.getenv("PORT")
    default_host = "0.0.0.0" if env_port else "127.0.0.1"
    try:
        default_port = int(env_port) if env_port else 8000
    except ValueError:
        default_port = 8000
    parser.add_argument("--host", default=default_host, help="bind address")
    parser.add_argument("--port", type=int, default=default_port, help="port (default 8000, or $PORT)")
    parser.add_argument("--reload", action="store_true", help="auto-reload on code changes")
    parser.add_argument("--open", action="store_true", help="open the browser after starting")
    args = parser.parse_args()

    if not FRONTEND_INDEX.exists():
        fail("frontend/index.html is missing — run this script from the project root.")

    check_requirements()
    ensure_env()

    try:
        with socket.create_connection(("127.0.0.1" if args.host in ("0.0.0.0", "::") else args.host, args.port), timeout=0.4):
            fail(
                f"Port {args.port} is already in use.\n"
                f"  Scope may already be running at http://localhost:{args.port}\n"
                f"  Otherwise start it on another port: python run.py --port {args.port + 1}"
            )
    except OSError:
        pass

    # The app resolves frontend/ relative to backend/, and its .env / SQLite
    # paths are relative to the process working directory, so run from backend/.
    os.chdir(BACKEND)
    sys.path.insert(0, str(BACKEND))

    shown_host = "localhost" if args.host in ("0.0.0.0", "::") else args.host
    url = f"http://{shown_host}:{args.port}"
    print("\n  Scope — Discover · Develop · Succeed")
    print(f"  Web app + API: {url}")
    print(f"  Health check:  {url}/api/health")
    print(f"  API docs:      {url}/docs\n")

    if args.open:
        threading.Thread(target=wait_and_open, args=(url, args.port), daemon=True).start()

    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        log_level="info",
    )


if __name__ == "__main__":
    main()
