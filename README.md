# Lifely AI

**A personal AI assistant for people with physical disabilities.**

Lifely AI is a context-aware personal assistant that learns each user's routines, preferences, accessibility needs, goals, and self-reported daily condition to provide practical, personalized decision support for everyday life.

---

## Problem Statement

People with physical disabilities face a continuous and often invisible burden of planning everyday life around energy, mobility, accessibility needs, appointments, routines, and changing physical conditions. Existing tools—such as calendars, reminder apps, health trackers, and productivity apps—address these needs separately and lack the personal context connecting them.

Lifely AI reduces this mental load by maintaining a living personal profile and combining user-provided information with calendar, weather, and semantic memory to deliver contextual assistance, daily briefings, emotional check-ins, and lightweight goal support.

---

## Core Features (V1)

1. **Intelligent Personal Profile**
   - Structured onboarding (disability type, mobility level, assistive devices, fatigue triggers, routines, accessibility preferences, and goals).
   - Ongoing memory extraction from conversations into a persistent profile and vector memory store.
   - Retrieval-augmented prompting so every response is contextualized without repeating questions.

2. **Ask Me Anything Assistant**
   - Conversational interface backed by the user's profile, long-term semantic memories, and current context.
   - Explicit safety guardrails that route medical diagnosis, medication dosage, legal advice, and emergency situations to appropriate professional care or emergency guidance.

3. **Daily Check-in & Morning Briefing**
   - Quick daily self-report for energy (1–5), pain (1–5), sleep quality, and optional notes.
   - Combines check-in data, calendar events, weather forecasts, and a deterministic rules engine to generate a personalized morning briefing.

4. **Emotional Well-being Companion**
   - Daily mood score (1–5) with optional notes and timestamped history.
   - Conversational support that references recent mood context alongside static breathing and journaling resources.

---

## Architecture Overview

![Lifely AI System Architecture & End-to-End Flow](docs/architecture.jpg)

Lifely AI uses a modular, stateful LangGraph agent workflow (`backend/app/agent/graph.py`):

```mermaid
flowchart TD
    START([START]) --> N1[Node 1: Ingest & Initialize]
    N1 --> N2[Node 2: Query Understanding]
    N2 --> N3{Node 3: Safety Check}
    N3 -->|redirect| N4a[Node 4a: Redirect Response]
    N3 -->|continue| N5[Node 5: Context Retrieval<br/>Profile, Memory, Check-in, External]
    N5 --> N6[Node 6: Context Assembly]
    N6 --> N7[Node 7: Response Generation]
    N4a --> N8[Node 8: Post-processing]
    N7 --> N8
    N8 --> N9[Node 9: Memory Extraction & Learning]
    N9 --> END([END])
```

---

## Tech Stack

- **Frontend:** React Native, Expo (`expo-router`), TypeScript
- **Backend:** Python, FastAPI, Pydantic, SQLAlchemy, Alembic
- **Database & Memory:** PostgreSQL, `pgvector` (hybrid/semantic retrieval)
- **AI & Orchestration:** LangChain, LangGraph, LLM APIs
- **External Context:** Google Calendar API, Weather API, Web Search API
- **Background & Notifications:** Redis, Celery, Expo Notifications / FCM
- **Testing & Infra:** Pytest, Docker, GitHub Actions, Sentry

---

## Current Implementation Status

### Backend (`backend/`)
- **Core & Auth:** FastAPI app (`app/main.py`), configuration, database setup, JWT/password security (`app/core/`), and authentication endpoints (`app/api/auth.py`).
- **Database Models (`app/models/`):** SQLAlchemy models for `users`, `user_profiles`, `user_memories`, `conversations`, `messages`, `daily_checkins`, `mood_checkins`, `integrations`, `goals`, `preference`, and `base`.
- **Profile API:** Profile endpoints and schemas (`app/api/profile.py`, `app/schemas/profile.py`).
- **Agent Workflow (`app/agent/`):**
  - Full compiled LangGraph workflow in `graph.py` (`build_lifely_graph`) stitching together Nodes 1–9 (`nodes.py`, `state.py`):
    - Node 1 (`ingest_and_initialize`), Node 2 (`query_understanding`), Node 3 (`safety_check` + `route_after_safety_check`), Node 4a (`redirect_response`), Node 5 (`context_retrieval` 5a–5d), Node 6 (`context_assembly`), Node 7 (`response_generation`), Node 8 (`post_processing`), Node 9 (`memory_extraction`).
  - Versioned YAML system prompts in `app/agent/prompts/` (`query_understanding/v1.yaml`, `response_generation/v1.yaml`, `memory_extraction/v1.yaml`) loaded via `load_prompt`.
  - Groq LLM helper (`app/core/llm.py`) and settings (`GROQ_API_KEY`, `GROQ_MODEL` in `app/core/config.py`).
  - Node 2 evaluation datasets (`lifely_node2_eval_100.csv`, `lifely_node2_eval_100.jsonl`, `nodes_2_testing.jsonl`).
- **Tests (`tests/`):** Pytest suites for authentication (`test_auth.py`) and profile (`test_profile.py`), plus Node 2 evaluation script (`tests/eval_node2.py`).

### Mobile (`mobile/`)
- **Expo Router App (`src/app/`):** Route structure for auth, onboarding, main tabs, check-in, briefing, settings, and profile.
- **UI & Features (`src/`):** Reusable components, feature modules, services, global state store, hooks, theme tokens, constants, types, and utilities.

---

## Getting Started

### Prerequisites
- Python 3.12+
- Node.js & npm
- Docker (for PostgreSQL)

### 1. Backend Setup

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Configure environment variables (copy .env.example to .env and add your GROQ_API_KEY)
cp .env.example .env

# Start PostgreSQL container (if already created)
docker start lifely-postgres

# Run the FastAPI server
uvicorn app.main:app --reload
```

Health check: `GET http://localhost:8000/health`

Run backend tests:
```bash
pytest
```

Run Node 2 evaluation (accuracy, macro-F1, safety recall, latency):
```bash
python tests/eval_node2.py --limit 10
# Or test deterministic fallback without an API key:
python tests/eval_node2.py --use-fallback
```

### 2. Mobile Setup

```bash
cd mobile

# Install dependencies
npm install

# Start Expo dev server
npm start
```

If testing on an Android device/emulator with a local backend:
```bash
adb reverse tcp:8000 tcp:8000
```

---

## Future Roadmap

- **Accessibility Navigator** – Location and route accessibility insights
- **Career Support** – Personalized workplace and career planning assistance
- **Education Support** – Study planning and academic accommodations support
