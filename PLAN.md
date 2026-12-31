# NFL Statistics Agent — Implementation Plan

> Historical implementation plan from December 2026. Planned items and model references may differ from the final implementation.

**Reference Specification:** [SPECIFICATION.md](./SPECIFICATION.md)  
**Project:** Google Cloud (project identifier redacted)  
**Service:** `nfl-stats-agent`  

---

## Overview
This plan outlines the phased implementation of the **NFL Statistics Agent**, a conversational web application that uses Gemini 2.5 Flash and `nflverse` data to provide quarterback statistics, comparisons, and projections. The build emphasizes security, observability (visual tool badges), and low-cost deployment on Google Cloud Run.

---

## Prerequisites & Dependencies
- **Python**: 3.12+ (available)
- **Core Libraries**:
  - `flask`: Web framework (available)
  - `google-genai`: Gemini 2.5 Flash SDK (available, v2.34.0)
  - `pandas`: Data manipulation (available)
  - `pyarrow`: Required for Parquet file support (**TO BE INSTALLED**)
  - `requests`: Network fetching (available)
  - `pytest`: Testing framework (**TO BE INSTALLED**)
  - `gunicorn`: Production WSGI server (**TO BE INSTALLED**)
- **External Access**:
  - `GEMINI_API_KEY` (Required for Phase 3 onwards)
  - Access to `github.com/nflverse/nflverse-data` (verified available for 2021-2024)

---

## Phased Task Breakdown

### Phase 1: Environment & Baseline Setup
- [ ] **Task 1.1: Project Initialization**
  - Create `requirements.txt` with: `flask`, `google-genai`, `pandas`, `pyarrow`, `requests`, `gunicorn`, `pytest`.
  - Create `.gitignore` to ignore `__pycache__`, `.pytest_cache`, `.venv`, and `data/*.parquet`.
  - **Verification**: `python3 -m pip install -r requirements.txt`
- [ ] **Task 1.2: Directory Structure**
  - Create `data/`, `static/`, `templates/`, and `tests/` directories.

### Phase 2: NFL Statistics Engine (Data Layer)
- [ ] **Task 2.1: Data Retrieval & Caching**
  - Implement `stats_service.py` to download/load `nflverse` Parquet files for 2021-2024.
  - Implement a `load_stats()` method that caches data in memory/locally.
- [ ] **Task 2.2: Fuzzy Name Matching & Lookups**
  - Use `difflib.get_close_matches` to resolve player names (e.g., "Pat Mahomes" -> "Patrick Mahomes").
  - Implement `get_qb_stats(name, season)` to return standard passing + rushing metrics.
- [ ] **Task 2.3: Comparison & Projection Logic**
  - Implement `compare_qbs(name_a, name_b, season)` calculating differentials.
  - Implement `calculate_projection(name, season)` using the linear pace formula with sample size warnings (< 4 games).
- [ ] **Verification**: `pytest tests/test_stats_service.py`

### Phase 3: Gemini Agent & Tooling Layer
- [ ] **Task 3.1: Tool Definitions**
  - Define `google.genai.types.Tool` schemas for the three custom tools.
- [ ] **Task 3.2: Agent Service Implementation**
  - Implement `agent_service.py` using `google.genai`.
  - Configure system instructions: cite `nflverse`, mention seasons, and handle tool call loops.
- [ ] **Task 3.3: Mocked Agent Testing**
  - Write tests for tool dispatching logic without hitting the live API.
- [ ] **Verification**: `pytest tests/test_agent_service.py`

### Phase 4: Flask Backend & API
- [ ] **Task 4.1: App Core & Routes**
  - Implement `app.py` with `/` (UI), `/health` (Service Status), and `/api/chat` (Chat Controller).
  - Ensure `/api/chat` is stateless (accepts full history).
- [ ] **Task 4.2: Security & Error Handling**
  - Add security headers (CSP, X-Frame-Options).
  - Handle Gemini API errors and player-not-found errors with suggestions.
- [ ] **Verification**: `python3 app.py` (Local test) and `pytest tests/test_api.py`

### Phase 5: UI & Frontend Experience
- [ ] **Task 5.1: HTML/CSS Base**
  - Implement `templates/index.html` with a modern chat layout.
  - Add prompt chips for common queries.
- [ ] **Task 5.2: JavaScript Chat Logic**
  - Implement `static/app.js` with markdown rendering and history management.
  - Implement **Visual Tool Badges** to display tool name, parameters, and results.
- [ ] **Verification**: Manual browser verification at `localhost:8080`.

### Phase 6: Production Readiness & Verification
- [ ] **Task 6.1: Pre-Deployment Tests**
  - Run the full test suite.
  - Run pre-deployment application validation.
- [ ] **Task 6.2: Dockerization**
  - Create a `Dockerfile` (Python 3.12-slim, non-root user).
  - Create `.dockerignore`.
  - **Verification**: `docker build -t nfl-stats-agent .` (if Docker is local).

### Phase 7: Deployment (Cloud Run)
- [ ] **Task 7.1: Secret Management**
  - Use `gcloud secrets create GEMINI_API_KEY` if it doesn't exist.
- [ ] **Task 7.2: Deployment Execution**
  - Deploy the container to Cloud Run with secure credential injection.
  - Set `--memory 1Gi --cpu 1 --min-instances 0 --max-instances 2`.
- [ ] **Task 7.3: Post-Deployment Audit**
  - Run post-deployment application and security checks.
- [ ] **Verification**: Successful health check at the live `project_url.txt` endpoint.

---

## Completion Criteria
- [ ] **Behavioral**: All three tools function correctly via the chat interface.
- [ ] **Observability**: Visual tool badges appear for every function call.
- [ ] **Security**: No secrets committed; API key injected via Secret Manager.
- [ ] **Reliability**: App survives a fresh cold start and correctly identifies "nflverse" as the source.
- [ ] **Compliance**: Passes all pre and post-deployment validation skills.
