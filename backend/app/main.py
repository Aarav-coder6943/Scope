from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse

from app.config import settings
from app.database import init_db
from app.routers import session, scan, chat, missions, learning, psychometric, growth


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Scope API",
    description="AI Career Guidance & Psychometric Assessment",
    version="2.0.0-lite",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(session.router)
app.include_router(scan.router)
app.include_router(chat.router)
app.include_router(missions.router)
app.include_router(learning.router)
app.include_router(psychometric.router)
app.include_router(growth.router)


def _scrub_validation_errors(errors: list) -> list:
    """Make validation errors JSON-safe.

    A malformed multipart upload puts the raw request body (bytes) into the
    error payload; FastAPI's default handler json-encodes it and raises
    UnicodeDecodeError, turning an honest 422 into a 500 + traceback.
    """
    safe: list = []
    for err in errors:
        item = dict(err)
        if isinstance(item.get("input"), (bytes, bytearray)):
            item["input"] = f"<{len(item['input'])} unreadable bytes>"
        ctx = item.get("ctx")
        if isinstance(ctx, dict):
            item["ctx"] = {
                k: (f"<{len(v)} unreadable bytes>" if isinstance(v, (bytes, bytearray)) else v)
                for k, v in ctx.items()
            }
        safe.append(item)
    return safe


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"detail": _scrub_validation_errors(exc.errors())},
    )


@app.get("/api/health")
def health():
    # Booleans only — never expose keys, models or routing internals beyond
    # which providers are usable so the UI can explain degraded behaviour.
    return {
        "status": "ok",
        "service": "Scope",
        "gemini_configured": settings.gemini_configured,
        "groq_configured": settings.groq_configured,
        "ai_configured": settings.any_ai_configured,
        "primary_provider": (settings.ai_primary_provider or "auto").lower(),
        "fallback_provider": (settings.ai_fallback_provider or "auto").lower(),
    }


frontend_dir = (Path(__file__).parent.parent.parent / "frontend").resolve()
index_html = frontend_dir / "index.html"


@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    # SPA catch-all: serve real files from the frontend dir only.
    # SECURITY: reject any path that escapes the frontend directory
    # (e.g. /%2e%2e/backend/.env previously leaked secrets).
    if full_path.startswith("api/"):
        return JSONResponse({"detail": "Not found"}, status_code=404)
    try:
        candidate = (frontend_dir / full_path).resolve()
    except (OSError, ValueError):
        return JSONResponse({"detail": "Not found"}, status_code=404)
    if candidate.is_relative_to(frontend_dir) and candidate.is_file():
        return FileResponse(str(candidate))
    if index_html.exists():
        return FileResponse(str(index_html))
    return JSONResponse({"detail": "Not found"}, status_code=404)
