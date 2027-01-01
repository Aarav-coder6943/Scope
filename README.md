# Scope

**Discover → Develop → Succeed.** An AI-powered career discovery and skill-development
platform for K-12 students: psychometric career discovery, textbook scanning, lecture
summaries, missions, stories, games, language help, study plans, wellness, and
progress reports for parents and teachers.

Scope is a single web application — a Python/FastAPI API that also serves the frontend.
It runs on Windows, macOS, Linux, or any container host.

> **Before you upload or deploy this folder:** it contains **no API keys and no
database**. Keys belong in your host's environment-variable settings (or a local
`backend/.env` that you never upload). If a key has ever been pasted into a chat,
email or issue, rotate it before deploying.

---

## Screenshot

![Scope web app — home with tutor and scanner hero, shortcut tiles and tool grid](docs/screenshots/scope-app.png)

## Awards & recognition

Scope — and its earlier hardware form, Robo S'Eye — has been judged at competitions
across India. Every certificate lives in [docs/certificates/](docs/certificates/).

| Competition | Result |
| --- | --- |
| **Invictus — The Young Entrepreneur of the Year Challenge 2026** (Amritsar, 10–11 Aug 2026) | Top 100, then **"Most Innovative Introductory Video of the Year"** |
| **Master's Union High School Startup League (HSSL) Season 4** (Nov 2025) | Qualified for Round 2 — **Top 50** teams |
| **Shaastra Junior Makeathon 2026** — IIT Madras, Seniors category | **Top 150** |
| **Bharat Innovation Challenge 2.0** — Lovely Professional University (20–21 Nov 2026) | **Grand Finale** on the university campus |
| **School Youth Ideathon 2025** (awarded at IIT Delhi, 18 Jan 2026) | **Top 500 in India** |
| **Samsung Solve for Tomorrow 2026** | Participation |
| **vivo Ignite 4th Edition — Tech for Good** | Participation |
| **Birdspiracy AI Competition 2026** | Participation (entered [WorkHop](https://github.com/Aarav-coder6943/WorkHop)) |

## The journey: from Robo S'Eye to Scope

Scope started as a hardware idea. **Robo S'Eye** ("Robotic Scientific Eye") was an
AI-powered audio-visual learning device: point its camera at a real object and it
explains the science behind it, instead of asking you to memorise a definition. Along
the way it was sketched as glasses, a pen and a working smart-glove prototype with a
touch screen — and pitched at competitions across India:

- **Master's Union HSSL Season 4 (Nov 2025)** — pitched Robo S'Eye; qualified for Round 2 (Top 50).
- **Shaastra Junior Makeathon 2026, IIT Madras** — ideation and immersion rounds in the Education & Entrepreneurship theme; Top 150.
- **School Youth Ideathon 2025** — a Robo S'Eye video entry that made the **Top 500 in India**.
- **Samsung Solve for Tomorrow** and **vivo Ignite** — the same idea carried into both national programs.
- **Invictus, August 2026** — the idea matured into **Scope**, the platform in this repository. With Bhavnimrat Kaur, Kanav Mehra and Ghameshwer Bhakhri, it took **Top 100** and won **Most Innovative Introductory Video of the Year**.
- **Bharat Innovation Challenge 2.0, November 2026** — Team Scope reached the **Grand Finale** at LPU.

The glove stayed a prototype; the software became this repository — the full platform,
from psychometric analysis to AI study tools, running on FastAPI with Gemini and Groq.

![Scope product infographic — AI-powered wearable smart glove](docs/history/scope-poster.png)

Design sketches, pitch decks and prototype videos from the journey live in
[docs/history/](docs/history/).

---
## Run it

**Windows — double-click `Start Scope.bat`.** It creates a private `.venv`,
installs dependencies, creates `backend/.env` from the template, and opens the app.
The first run takes a minute; later runs start immediately.

Manual (any OS), requires **Python 3.10+** (3.11/3.12 recommended):

```bash
# 1. Install dependencies (use a virtualenv if you prefer)
python -m pip install -r backend/requirements.txt

# 2. Configure keys (optional to browse the UI, required for AI features)
cp backend/.env.example backend/.env      # then edit backend/.env

# 3. Run
python run.py --open
```

Open <http://localhost:8000>. The same server exposes the API at `/api/*` and
interactive API docs at `/docs`. `run.py` honours `PORT` (and binds `0.0.0.0`)
when the variable is set, so it also works on hosts that run a process directly.

### Useful options

```bash
python run.py --port 8080        # different port
python run.py --host 0.0.0.0     # reachable from other devices on your network
python run.py --reload           # auto-reload while editing
python run.py --open             # open the browser when ready
```

### Verify the installation

```bash
curl http://localhost:8000/api/health
# {"status":"ok", ..., "ai_configured": true, ...}
```

`ai_configured` is `false` until at least one of `GEMINI_API_KEY` / `GROQ_API_KEY` is set.
Everything that does not need AI (Knowledge Hub, wellness tips, breathing exercise,
teacher dashboard, saved data) still works without keys.

---

## Configuration

All configuration is server-side in `backend/.env` (git-ignored, never sent to the
browser). See `backend/.env.example` for the full list.

| Variable | Purpose |
| --- | --- |
| `GEMINI_API_KEY` | Gemini key used for vision, long-context and reasoning tasks. |
| `GEMINI_API_KEY_2`, `_3` | Optional extra keys, rotated to on rate limits. |
| `GEMINI_MODEL` | Primary Gemini model (default `gemini-flash-latest`). |
| `GEMINI_FALLBACK_MODEL` | Second Gemini model with its own quota pool; empty disables. |
| `GROQ_API_KEY` | Groq key for fast, short text tasks. |
| `GROQ_MODEL` | Groq model ID (default `openai/gpt-oss-120b`). |
| `GROQ_FALLBACK_MODEL` | Used if the primary Groq model ID is retired. |
| `GROQ_VISION_MODEL` | Vision Groq model, used only if vision is routed to Groq. |
| `AI_PRIMARY_PROVIDER` | `auto` (recommended), `groq`, or `gemini`. |
| `AI_FALLBACK_PROVIDER` | `auto`, `none`, `groq`, or `gemini`. |
| `AI_COOLDOWN_SECONDS` | How long a failing provider is skipped (default 30). |
| `DATABASE_URL` | SQLite path; default `sqlite:///./robo_seye.db` inside `backend/`. |
| `CORS_ORIGINS` | Comma-separated origins, only needed if hosting the UI elsewhere. |

### AI provider architecture

```
routers/  →  services/ai/features.py  →  services/ai/router.py  →  providers/gemini.py
                                                              └→  providers/groq.py
```

Routers never call a provider directly. Each feature builds one provider-agnostic
request with a routing `task`, and the central router chooses the provider, handles
fallback, key rotation, cooldowns, timeouts and latency logging
(`ai task=… provider=… ms=… ok=… fallback=…`, no prompts or keys).

With `AI_PRIMARY_PROVIDER=auto`:

| Routed to **Groq** first (short, latency-sensitive) | Routed to **Gemini** first (vision / reasoning / long context) |
| --- | --- |
| chat, translation, English help, story, game, mission generation, class-text summary, affirmations, parent-report narrative | textbook & chapter image analysis, object focus, class audio, psychometric questions & analysis, study plans, profile recommendations, mission evaluation |

Fallback is used only for transient failures (rate limit, timeout, capacity, auth
misconfiguration) and never switches mid-stream. Forced-provider configurations also
work in the reverse direction (`AI_PRIMARY_PROVIDER=gemini` with
`AI_FALLBACK_PROVIDER=groq`).

Chat replies stream token-by-token over Server-Sent Events (`POST /api/chat/stream`),
so the first words appear in well under a second with Groq. Provider fallback only
engages before the first token; a mid-stream failure is reported as a readable error
event instead of garbled output. `POST /api/chat` remains available as the
non-streaming API.

### Security notes

- API keys are read only on the server and never logged, bundled, or returned.
- The SPA catch-all rejects paths that escape `frontend/` (`/%2e%2e/backend/.env`
  returns the app, not secrets).
- Unknown `/api/*` routes return a JSON 404.
- `.env` and the SQLite database are git-ignored. Set a real `DATABASE_URL` and use a
  persistent disk when deploying; treat the database as student data.

---

## Features

| Area | What works |
| --- | --- |
| Onboarding | Name/class/curriculum/location, session restore, XP and badges |
| Discover | Psychometric assessment (RIASEC + Big Five), cached questions, saved result |
| Develop | Textbook scan, chapter summary, object science, class summary (text/audio/recording), story, games, missions with AI review, translation, English modes |
| Succeed | Study plans, exam prep, homework help, profile recommendations, Knowledge Hub |
| Progress | XP/streak/achievements, parent report from real activity, teacher dashboard aggregates |
| Wellbeing | Breathing exercise, curated stress tips, AI affirmations with an honest fallback label |
| Capture | In-browser camera capture (`getUserMedia`) for the textbook and chapter scans: permission and no-camera errors, camera picker, preview before submit, then the same analysis pipeline as file upload. File upload remains available everywhere the camera is. Needs HTTPS (or localhost). |
| Display | Dedicated 320×480 portrait display mode via the top-right toggle: re-laid-out single column with bottom navigation, tight margins, readable type, no horizontal scroll, dialogs inside the column, persisted across reloads. Standard responsive layout is unchanged until toggled. |

AI results are always validated before storage or display. Where an AI call cannot be
made, features either degrade with a clear message or use a labelled non-AI fallback;
nothing is faked.

---

## Design

The interface follows a **Field Manual** direction — editorial typography meeting
industrial instrumentation. Typography carries the hierarchy; decoration does not.

- **Type does the work.** Fraunces for display headings, Public Sans for body text,
  IBM Plex Mono for labels, numbering and status lines. All three are vendored locally,
  so the app renders identically offline.
- **Navigation is visual.** Every tool is a tile with a custom line icon in a tinted
  chip — amber for study, pine for exams, sage for wellbeing — with hover lift, pressed
  feedback and a staggered entrance. The home screen opens with a hero pair (the tutor
  and the scanner), shortcut tiles and an XP/badge readout. Sidebar entries and page
  headers carry their own icons so each destination is recognisable at a glance.
  Editorial index rows remain where a list genuinely fits: Knowledge Hub articles and
  the five study principles.
- **AI answers are documents.** Results render as sheets with kicker / head / rule
  sections; short answers render as a single pull quote.
- **Scanning reads as instrumentation.** Textbook and chapter scans open into a dark
  viewfinder with corner brackets, a mono status line (`● READY`, `SCANNING`), numbered
  capture steps and a scan-line sweep while reading — a tool, not a chat card.
- **A controlled palette.** Paper `#F2EFE8`, ink, pine `#125048`, amber `#A85A08`,
  sage `#3F6B4E`; brick red is reserved for errors. No gradients, glows or glass
  effects — colour marks categories, it does not decorate.
- **Light and dark, both designed.** The dark theme is a full re-tone — warm
  near-black paper, lifted ink, re-mixed tinted chips, lightened accent text —
  not an inverted palette; the viewfinder stays dark in both. The system
  preference is followed until you pick a side with the sun/moon toggle, and
  the choice is persisted.
- **A separate 320×480 composition** for the Pi display: bottom navigation, stacked
  hero tiles, two-column tool grids, touch-sized targets and a re-flowed single column
  — not a shrunken desktop layout.

Loading, empty and error states are designed surfaces (mono status lines, plain-language
errors with a left rule), and motion is limited to purposeful feedback with
`prefers-reduced-motion` respected.

---

## Testing

```bash
python -m pip install -r backend/requirements-dev.txt
cd backend
python -m pytest tests -q          # 80 tests, mocked AI + temp database
```

Frontend syntax check:

```bash
node --check frontend/assets/app.js
```

Live AI checks require keys in `backend/.env`. Gemini's free tier is limited per model
(roughly 20 requests/day, 5/minute), so the app uses a second Gemini model and Groq
where configured. With no quota left, the AI features report that the service is busy;
the non-AI features continue to work.

---

## Deployment

**Live deployment:** https://scope-zbf6.onrender.com (Render free tier, Singapore region,
HTTPS included). The service deploys automatically from `main` on GitHub; keys are set as
dashboard-side environment variables only.

Any host that runs Python or Docker works. The app serves frontend and API from one
origin, so no separate static hosting or CORS setup is needed. The folder is ready to
upload as-is: no keys, no database, no local environments.

**Required settings on every host** (set them in the dashboard, not in files):

| Variable | Value |
| --- | --- |
| `GROQ_API_KEY` | your Groq key |
| `GEMINI_API_KEY` | your Gemini key |
| `DATABASE_URL` | a path on persistent storage, e.g. `sqlite:////var/data/scope.db` |

Everything else is optional; see `backend/.env.example`.

**One-click host configs included**

- `Dockerfile` — any container host (Render, Fly.io, Railway, VPS, Docker Desktop):

  ```bash
  docker build -t scope .
  docker run -p 8000:8000 -e GROQ_API_KEY=... -e GEMINI_API_KEY=... \
    -e DATABASE_URL=sqlite:////data/scope.db -v scope-data:/data scope
  ```

- `render.yaml` — Render blueprint (uses `sync: false` for secrets, so keys are only
  ever entered in the dashboard).
- `railway.json` + `Procfile` — Railway, Heroku and similar buildpack hosts.

**Manual hosting**

- Build: `pip install -r backend/requirements.txt`
- Start: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Health check: `/api/health`
- Attach a persistent disk for SQLite (free tiers without a disk reset data on every
  deploy) or point `DATABASE_URL` at a managed database.

**Camera note:** browsers only expose the camera on secure origins, so the capture
feature works on the app's HTTPS URL (or `localhost`) — plain-HTTP LAN addresses fall
back to file upload with an explicit message.

### Running on a Raspberry Pi

The Pi only needs a browser; everything runs in the cloud.

1. Open the deployed HTTPS URL in the Pi's browser (Chromium) — full screen or kiosk
   mode (`chromium-browser --kiosk <url>`).
2. Toggle the top-right **320×480** button once; the mode is remembered on that
   device, so the kiosk boots straight into the portrait layout.
3. Grant camera permission when prompted (the site is HTTPS, so the prompt appears).
   The camera button then captures textbook pages straight into the scan pipeline.
4. If the Pi's browser is set to a plain-HTTP LAN address instead, the camera is
   blocked by the browser — use **Upload Photo** or the HTTPS URL.

---

## Project layout

```
Start Scope.bat         double-click launcher (Windows)
run.py                  cross-platform launcher
Procfile, render.yaml, railway.json, Dockerfile   host configs
backend/app/
  main.py               FastAPI app, health check, SPA + static serving
  config.py             environment-backed settings
  routers/              session, scan, chat, missions, learning, psychometric, growth
  services/ai/          router, feature functions, providers, error classification
  services/             context, normalization, content, database models
  prompts/              system prompts
  tests/                pytest suite
frontend/
  index.html            app shell (all screens)
  assets/app.js         UI logic and API calls
  assets/app.css        design system (paper / ink / pine)
  assets/fonts/         locally vendored fonts (works offline)
backend/.env.example    documented configuration template
docs/
  certificates/          competition certificates (PDF/JPEG)
  history/               sketches, pitch decks and prototype videos
  screenshots/           app screenshots used in this README
```

---

## Known limitations

- SQLite is single-node. Multi-instance deployments need a shared database.
- The free Render deployment has no persistent disk: session data (XP, streaks, scans)
  resets on each redeploy or service restart, and the service sleeps after ~15 min
  idle (first request then takes ~30 s to wake). Attaching a Render disk (paid) or
  setting `DATABASE_URL` to a managed database removes both issues.
- There is no authentication: the app is designed for one trusted deployment
  (classroom device, family, demo) and identifies students by browser session.
- Gemini free-tier quotas can make AI features temporarily unavailable; Groq keys
  reduce this for the light tasks.
- Audio lecture analysis depends on the Gemini model's audio input support; there is no
  speech-to-text fallback provider yet, so it is unavailable while Gemini quota is spent.
- Vision tasks fall back to Groq's vision model when Gemini is unavailable, which is
  slower (typically 20–35 s per page) than Gemini's image models.

---

**About the author:** I'm Aarav, a 15-year-old developer, and this is one of my
self-taught experiments. Found a bug or have an idea? Open an issue — I'd love to hear it.