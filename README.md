# 🔥 BurnoutRadar

> **Developer burnout detection and prevention dashboard.**  
> Analyses git commit patterns and self-reported mood check-ins to surface burnout risk early — before it escalates.

[![CI](https://github.com/YOUR_ORG/burnout-radar/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_ORG/burnout-radar/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-purple.svg)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://python.org)
[![React 18](https://img.shields.io/badge/React-18-61DAFB.svg)](https://react.dev)

---

## ✨ Features

| Feature | Description |
|---|---|
| **Burnout Risk Score** | Weighted algorithm combining late-night commits, weekend work, velocity spikes, and mood |
| **Commit Hour Heatmap** | 24-hour bar chart highlighting dangerous late-night coding patterns |
| **Mood Check-Ins** | Daily 1–5 emoji scale with optional notes |
| **Weekly Report** | Total commits, late-night count, weekend count, busiest day, avg mood |
| **Team Leaderboard** | Ranks all tracked developers by current risk score |
| **REST API** | Full OpenAPI / Swagger docs at `/docs` |
| **Bulk Ingestion** | Import git history via POST `/commits/bulk` |

---

## 🏗 Architecture

```
burnout-radar/
├── backend/           # FastAPI + SQLAlchemy + SQLite/PostgreSQL
│   ├── src/
│   │   ├── main.py          # App entry point
│   │   ├── models.py        # ORM models
│   │   ├── schemas.py       # Pydantic request/response schemas
│   │   ├── database.py      # DB session management
│   │   ├── routers/         # commits, mood, analysis, repos
│   │   └── analyzers/       # burnout_score, pattern_detector
│   └── tests/               # pytest unit + integration tests
├── frontend/          # React 18 + Vite + Tailwind + Chart.js
│   └── src/
│       ├── components/      # Dashboard, RiskMeter, CommitHeatmap, MoodTracker, WeeklyReport
│       └── hooks/           # useApi
├── docker/            # nginx config
├── Dockerfile.backend
├── Dockerfile.frontend
├── docker-compose.yml
└── .github/workflows/ci.yml
```

**Risk Score Formula:**
```
risk = late_night_ratio × 0.30
     + weekend_ratio    × 0.25
     + velocity_spike   × 0.20
     + mood_deficit     × 0.25
```

---

## 🚀 Quick Start

### Option A — Docker Compose (recommended)

```bash
git clone https://github.com/YOUR_ORG/burnout-radar
cd burnout-radar
cp .env.example .env
docker-compose up --build
```

- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/docs

### Option B — Local development

**Backend:**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn src.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev        # http://localhost:3000
```

---

## 📡 API Reference

Full interactive docs: `GET /docs` (Swagger UI)

### Key Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `POST` | `/commits/` | Ingest single commit |
| `POST` | `/commits/bulk` | Bulk ingest commits |
| `GET` | `/commits/` | List commits (filter by email, repo, days) |
| `POST` | `/mood/` | Log a mood check-in (score 1–5) |
| `GET` | `/mood/average` | Average mood for a developer |
| `GET` | `/analysis/burnout` | Compute burnout risk snapshot |
| `GET` | `/analysis/weekly-report` | Weekly work-rhythm report |
| `GET` | `/analysis/summary` | Developer summary card |
| `GET` | `/analysis/leaderboard` | Team risk leaderboard |
| `POST` | `/repos/` | Register a repository |

### Example: Ingest git history

```bash
# Extract last 100 commits from a repo
git log --pretty=format:'%H|%ae|%an|%ci|%s' -100 | while IFS='|' read hash email name date msg; do
  curl -s -X POST http://localhost:8000/commits/ \
    -H "Content-Type: application/json" \
    -d "{\"repo_name\":\"my-repo\",\"commit_hash\":\"$hash\",\"author_email\":\"$email\",\"author_name\":\"$name\",\"committed_at\":\"$date\",\"message\":\"$msg\"}"
done
```

### Example: Log mood

```bash
curl -X POST http://localhost:8000/mood/ \
  -H "Content-Type: application/json" \
  -d '{"author_email":"dev@example.com","score":4,"notes":"Shipped the feature!"}'
```

---

## 🧪 Testing

```bash
cd backend
pip install -r requirements.txt
pytest tests/ -v
```

Lint:
```bash
flake8 src --max-line-length=100
```

---

## 🔒 Security Notes

- Input validation via Pydantic on all endpoints
- Duplicate commit ingestion is idempotent (no duplicate records)
- Non-root Docker user
- `SECRET_KEY` env var required in production
- Tighten `ALLOWED_ORIGINS` for CORS in production

---

## 🤝 Contributing

1. Fork the repo
2. Create a branch: `git checkout -b feat/my-feature`
3. Commit with conventional commits: `feat:`, `fix:`, `docs:`
4. Push and open a PR against `main`

---

## 📋 Known Limitations

- Authentication/authorisation is not yet implemented — suitable for internal/team use only
- Git importer is manual (bash script); a background sync daemon is planned
- PostgreSQL support is available but not battle-tested; SQLite default works for small teams
- No email/Slack alerting when risk crosses a threshold (roadmap)

---

## 📄 License

[MIT](LICENSE) © 2026 BurnoutRadar Contributors
