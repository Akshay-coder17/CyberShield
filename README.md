# CyberShield — Agentic AI Cybersecurity Training Platform

CyberShield is a gamified cybersecurity training platform where users act as Blue Team defenders responding to AI-generated cyber attack scenarios. A central Orchestrator coordinates 5 specialized AI agents that personalize every aspect of the learning experience.

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- An Anthropic API key

### 1. Backend Setup

```bash
cd backend

# Copy and fill in your environment variables
copy .env.example .env
# Edit .env and set ANTHROPIC_API_KEY and SECRET_KEY

# Install dependencies
pip install -r requirements.txt

# Start the API server
uvicorn main:app --reload
```

Backend runs at: http://localhost:8000  
API docs at: http://localhost:8000/docs

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start the dev server
npm run dev
```

Frontend runs at: http://localhost:5173

---

## Architecture

### Agentic AI System

| Agent | Role |
|---|---|
| **OrchestratorAgent** | Coordinates all agents, owns DB writes, manages session flow |
| **ProfilerAgent** | Builds and updates the learner skill map after every response |
| **ScenarioGeneratorAgent** | Generates realistic SIEM/EDR incident scenarios with 4 defensible options |
| **EvaluatorAgent** | Evaluates user choices with calibrated feedback by user type |
| **ProgressNarratorAgent** | Writes post-session debrief comparing cross-session performance |
| **CurriculumPlannerAgent** | Plans session topic sequence with prerequisite enforcement |

All agents use `claude-sonnet-4-20250514` via the Anthropic Python SDK and return structured JSON.

### Core Rules

1. All 4 options are defensible — no obviously wrong answers
2. One option is optimal (+10 XP), others are suboptimal (+5), risky (-5), or critical (-10)
3. Difficulty framed by user type: Student / Professional / Enterprise
4. Sessions can be paused, resumed, or called off without XP penalty
5. Users choose topics; AI respects selection and enforces prerequisites
6. Cross-session patterns tracked, not just within-session scores

### Scoring

| Verdict | XP |
|---|---|
| Optimal | +10 |
| Suboptimal | +5 |
| Risky | -5 |
| Critical | -10 |

**Levels:** Beginner (0–79 XP) → Intermediate (80–199 XP) → Advanced (200+ XP)

---

## Tech Stack

**Backend:** FastAPI · SQLAlchemy · SQLite · python-jose (JWT) · Passlib/bcrypt · Anthropic SDK · Pydantic v2

**Frontend:** React 18 · Vite · React Router v6 · Tailwind CSS · Recharts · Axios

---

## Environment Variables (backend/.env)

```
ANTHROPIC_API_KEY=your_key_here
SECRET_KEY=your_jwt_secret_minimum_32_chars
ACCESS_TOKEN_EXPIRE_MINUTES=1440
DATABASE_URL=sqlite:///./cybershield.db
ENVIRONMENT=development
```

---

## Project Structure

```
cybershield/
├── backend/
│   ├── agents/          # 5 AI agents + orchestrator
│   ├── models/          # SQLAlchemy ORM models
│   ├── routes/          # FastAPI route handlers
│   ├── schemas/         # Pydantic validation schemas
│   ├── main.py          # App entry point
│   ├── config.py        # Environment configuration
│   └── database.py      # DB session and init
└── frontend/
    └── src/
        ├── components/  # Reusable UI components
        ├── context/     # Auth and Session React contexts
        ├── hooks/       # useAuth, useSession
        ├── pages/       # All 10 page components
        ├── services/    # Axios API client
        └── utils/       # Shared helpers
```

---

## Available Topics

- Network Security
- Endpoint Security
- Cloud Security *(requires Network Security)*
- Identity & Access Management
- Incident Response
- Threat Intelligence *(requires Incident Response)*
- Malware Analysis *(requires Endpoint Security)*
- Social Engineering
- Secure Coding
- Compliance & GRC *(requires Incident Response)*
