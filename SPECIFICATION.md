# NFL Statistics Agent Web Application — Specification Document

> Historical project specification from December 2026. Planned features, seasons, model versions, and deployment details may differ from the final implementation; refer to the README and source code for the implemented scope.

**CS 430 Final Project Specification**  
**Document Version:** 1.0.0  
**Target Project:** Google Cloud (project identifier redacted)  
**Cloud Run Service:** `nfl-stats-agent` (Region: `us-central1`)  
**Status:** Approved & Binding  

---

## 1. Title & Executive Summary

### 1.1 Project Overview
The **NFL Statistics Agent** is a full-stack, cloud-native conversational web application designed to assist football enthusiasts, fantasy managers, and sports analysts in querying, comparing, and projecting NFL quarterback performances. Built specifically for CS 430, the system combines a lightweight Python Flask backend with Google's latest Gemini 2.5 Flash model via native tool function calling.

### 1.2 Key Objectives
- **Reliable, Free NFL Data**: Source quarterback regular-season statistics for 2021 through 2025 (and 2026 when available) from `nflverse` with local caching and offline fallback, requiring zero paid subscriptions or proprietary API keys.
- **Three Custom Agent Tools**:
  1. `get_quarterback_stats`: Retrieve verified single-season passing and rushing stats.
  2. `compare_quarterbacks`: Multi-dimensional head-to-head comparison of two quarterbacks in a given season.
  3. `calculate_17_game_projection`: Compute statistical pace scaled to a full 17-game NFL regular season with sample size disclaimers.
- **Explainable AI with Visual Tool Badges**: Transparently display tool invocations, parameters, execution latency, data sources, and season indicators in the frontend chat UI.
- **Enterprise-Grade Security & Low-Cost Cloud Run Deployment**: Adhere to Google Cloud best practices using Secret Manager for `GEMINI_API_KEY` injection, zero-scale Cloud Run configuration (1 vCPU, 1GiB RAM, min instances 0), automated health endpoints, and comprehensive pre/post-deployment verification.
- **Pedagogical Clarity**: Designed with clean, idiomatic architecture so an undergraduate student can easily explain every architectural layer during a video screencast.

---

## 2. System Architecture & Design

### 2.1 Architectural Diagram
The application follows a clean 3-tier architecture:

```mermaid
flowchart TD
    subgraph Client["Frontend Client (Browser)"]
        UI["Chat Interface (HTML5 / Vanilla CSS / JS)"]
        Badges["Visual Tool Execution Badges"]
        PromptChips["Quick-Prompt Action Chips"]
    end

    subgraph CloudRun["Google Cloud Run (nfl-stats-agent)"]
        subgraph FlaskApp["Flask Web Application (Port 8080)"]
            Routes["HTTP Routes (/ , /health , /api/chat)"]
            ChatController["Chat Controller (Stateless)"]
        end

        subgraph GeminiAgent["Gemini Agent Layer (google-genai)"]
            GenAIClient["Gemini 2.5 Flash Client"]
            ToolDispatcher["Tool Function Dispatcher"]
            ToolSchemas["Tool Declarations & Function Calling"]
        end

        subgraph StatsEngine["NFL Statistics Engine"]
            StatsService["Stats Service (Lookup & Math)"]
            FuzzyMatcher["Fuzzy Player Name Matcher (difflib)"]
            LocalCache["Local Parquet/JSON Data Cache (2021-2026)"]
            FallbackData["Bundled Fallback Dataset"]
        end
    end

    subgraph ExternalServices["External Cloud & Data Sources"]
        SecretManager["Google Secret Manager (GEMINI_API_KEY)"]
        NFLVerse["nflverse Open Data Repository (GitHub)"]
        GeminiAPI["Google Gemini AI API (Vertex/GenAI)"]
    end

    UI -->|"POST /api/chat (Message History)"| Routes
    UI -->|"GET /health"| Routes
    Routes --> ChatController
    ChatController --> GenAIClient
    GenAIClient <-->|"Tool Calling (Loop)"| ToolDispatcher
    ToolDispatcher --> StatsService
    StatsService --> FuzzyMatcher
    StatsService --> LocalCache
    LocalCache -.->|"Fetch/Refresh"| NFLVerse
    LocalCache -.->|"Offline Fallback"| FallbackData
    GenAIClient <-->|"Inference & Function Calling"| GeminiAPI
    SecretManager -.->|"Injected as Env Var"| CloudRun
```

### 2.2 Sequence Diagram: Multi-Turn Chat with Function Calling

```mermaid
sequenceDiagram
    autonumber
    actor User as User Browser
    participant Flask as Flask Server (/api/chat)
    participant Gemini as Gemini 2.5 Flash
    participant Tools as Tool Dispatcher
    participant Stats as NFL Stats Service

    User->>Flask: POST /api/chat {messages: [...]}
    Flask->>Gemini: generate_content(contents=messages, tools=[ToolDeclarations])
    alt Gemini requires statistical data
        Gemini-->>Flask: function_call: get_quarterback_stats(player="Josh Allen", season=2024)
        Flask->>Tools: execute("get_quarterback_stats", args)
        Tools->>Stats: lookup_qb_stats("Josh Allen", 2024)
        Stats-->>Tools: QuarterbackSeasonStats JSON (Passing & Rushing)
        Tools-->>Flask: Tool execution result + metadata (latency, source)
        Flask->>Gemini: send function_response to continue turn
        Gemini-->>Flask: Final Natural Language Synthesis (with citations)
    else Direct conversational query
        Gemini-->>Flask: Direct Response
    end
    Flask-->>User: HTTP 200 {reply: "...", tool_calls: [{name, args, result, duration_ms}], status: "success"}
    User->>User: Render markdown reply + interactive Visual Tool Badges
```

### 2.3 17-Game Projection Engine Flow

```mermaid
flowchart LR
    A[Input: Player & Season] --> B[Retrieve Actual Stats]
    B --> C{Games Played Check}
    C -->|Games == 0| D[Return Error: No games played / Did not play]
    C -->|Games == 17| E[Return Actuals + Notice: Full 17-Game Season Completed]
    C -->|1 <= Games < 4| F[Compute Linear Pace: Stat / Games * 17]
    C -->|4 <= Games < 17| G[Compute Linear Pace: Stat / Games * 17]
    F --> H[Attach Warning: Small Sample Size < 4 Games]
    G --> I[Attach Standard Projection Metadata]
    H --> J[Return Projection Schema]
    I --> J
    E --> J
```

---

## 3. Data Schemas & API Contracts

### 3.1 Domain Data Model: Quarterback Statistics
Every statistic must explicitly attribute its season, games played, and data source.

```python
from dataclasses import dataclass
from typing import Optional, Dict, Any

@dataclass
class QuarterbackSeasonStats:
    player_name: str
    season: int
    team: str
    games_played: int
    completions: int
    attempts: int
    completion_percentage: float  # (completions / attempts) * 100
    passing_yards: int
    passing_tds: int
    interceptions: int
    passer_rating: float         # NFL formula (scale 0 - 158.3)
    rushing_yards: int
    rushing_tds: int
    data_source: str             # "nflverse (verified open stats)"
    is_incomplete_season: bool   # True if games_played < 17
```

### 3.2 Three Custom Agent Tools

#### Tool 1: `get_quarterback_stats`
- **Description**: Retrieves official season-level passing and rushing statistics for an NFL quarterback in a specified season.
- **Parameters**:
  - `player_name` (`string`, required): Full name of the quarterback (e.g., "Patrick Mahomes", "Lamar Jackson").
  - `season` (`integer`, optional, default: 2024): NFL season year (supported: 2021 through 2025/2026).
- **Return Type (`dict`)**:
  ```json
  {
    "status": "success",
    "player_name": "Patrick Mahomes",
    "season": 2024,
    "team": "KC",
    "games_played": 16,
    "completions": 392,
    "attempts": 581,
    "completion_percentage": 67.5,
    "passing_yards": 3928,
    "passing_tds": 26,
    "interceptions": 11,
    "passer_rating": 93.4,
    "rushing_yards": 412,
    "rushing_tds": 2,
    "data_source": "nflverse (verified open stats)",
    "is_incomplete_season": true
  }
  ```

#### Tool 2: `compare_quarterbacks`
- **Description**: Compares two NFL quarterbacks head-to-head for a given season across passing, efficiency, and rushing metrics with mathematical differentials.
- **Parameters**:
  - `player_a` (`string`, required): Name of the first quarterback.
  - `player_b` (`string`, required): Name of the second quarterback.
  - `season` (`integer`, optional, default: 2024): NFL season year.
- **Return Type (`dict`)**:
  ```json
  {
    "status": "success",
    "season": 2024,
    "data_source": "nflverse (verified open stats)",
    "player_a": {
      "name": "Josh Allen",
      "team": "BUF",
      "games_played": 17,
      "passing_yards": 3731,
      "passing_tds": 28,
      "interceptions": 6,
      "completion_percentage": 63.6,
      "passer_rating": 101.4,
      "rushing_yards": 531,
      "rushing_tds": 12
    },
    "player_b": {
      "name": "Lamar Jackson",
      "team": "BAL",
      "games_played": 16,
      "passing_yards": 4173,
      "passing_tds": 41,
      "interceptions": 4,
      "completion_percentage": 67.8,
      "passer_rating": 119.6,
      "rushing_yards": 915,
      "rushing_tds": 4
    },
    "differentials": {
      "passing_yards": -442,
      "passing_tds": -13,
      "interceptions": 2,
      "passer_rating": -18.2,
      "rushing_yards": -384,
      "rushing_tds": 8
    }
  }
  ```

#### Tool 3: `calculate_17_game_projection`
- **Description**: Calculates a quarterback's statistical pace scaled to a full 17-game NFL regular season based on their per-game averages in a specified season.
- **Parameters**:
  - `player_name` (`string`, required): Name of the quarterback.
  - `season` (`integer`, optional, default: 2024): NFL season year.
- **Projection Formula**:
  $$\text{Projected Metric} = \text{round}\left( \frac{\text{Actual Metric}}{\text{Games Played}} \times 17 \right)$$
- **Return Type (`dict`)**:
  ```json
  {
    "status": "success",
    "player_name": "C.J. Stroud",
    "season": 2023,
    "team": "HOU",
    "games_played": 15,
    "games_remaining_in_17_game_pace": 2,
    "pace_multiplier": 1.133,
    "sample_size_warning": null,
    "season_status": "Season complete (15 of 17 games played due to missed games)",
    "actual_stats": {
      "passing_yards": 4108,
      "passing_tds": 23,
      "interceptions": 5,
      "rushing_yards": 167,
      "rushing_tds": 3
    },
    "projected_17_game_stats": {
      "passing_yards": 4656,
      "passing_tds": 26,
      "interceptions": 6,
      "rushing_yards": 189,
      "rushing_tds": 3
    },
    "data_source": "nflverse (verified open stats)"
  }
  ```

---

### 3.3 HTTP Endpoints Specification

#### 1. `GET /`
- **Purpose**: Serves the single-page chat web application.
- **Response**: `200 OK`, `Content-Type: text/html`.

#### 2. `GET /health`
- **Purpose**: Operational health check for Google Cloud Run container readiness and synthetic monitoring.
- **Response**: `200 OK`, `Content-Type: application/json`
  ```json
  {
    "status": "healthy",
    "service": "nfl-stats-agent",
    "gemini_configured": true,
    "seasons_cached": [2021, 2022, 2023, 2024, 2025],
    "total_quarterbacks": 142,
    "data_source": "nflverse",
    "timestamp": "2026-12-09T18:00:00Z"
  }
  ```

#### 3. `POST /api/chat`
- **Purpose**: Main conversational chat endpoint executing Gemini 2.5 Flash function calling.
- **Headers**: `Content-Type: application/json`
- **Request Payload**:
  ```json
  {
    "messages": [
      {"role": "user", "content": "How did Josh Allen perform in 2024?"}
    ]
  }
  ```
- **Response Payload (`200 OK`)**:
  ```json
  {
    "reply": "In the 2024 NFL regular season, Josh Allen played all 17 games for the Buffalo Bills...",
    "tool_calls": [
      {
        "tool": "get_quarterback_stats",
        "parameters": {"player_name": "Josh Allen", "season": 2024},
        "summary": "Retrieved stats for Josh Allen (17 GP, 3731 Pass Yds, 28 TD, 12 Rush TD)",
        "duration_ms": 12,
        "source": "nflverse (verified open stats)"
      }
    ],
    "status": "success"
  }
  ```
- **Error Response (`400 Bad Request` or `500 Internal Error`)**:
  ```json
  {
    "status": "error",
    "error": "Player 'Patrik Mahoms' not found. Did you mean 'Patrick Mahomes'?",
    "suggestions": ["Patrick Mahomes"]
  }
  ```

---

## 4. Resolved Design Decisions

| Category | Decision | Rationale |
| :--- | :--- | :--- |
| **Data Source** | `nflverse` with local Parquet/JSON caching + bundled fallback | Publicly available, zero authentication required, official play-by-play/season aggregate data, reliable uptime, and zero API subscription costs. |
| **Supported Seasons** | 2021 through 2025 (plus 2026 if available) | Covers modern 17-game NFL era (instituted in 2021). Clearly labels incomplete/in-progress seasons. |
| **AI SDK & Model** | `google-genai` with `gemini-2.5-flash` | Latest Google GenAI SDK release, high speed, cost-effective inference, and robust native tool/function calling support. |
| **State Management** | Client-managed conversation history | Server remains completely stateless, allowing Cloud Run to scale horizontally to zero or multiple instances without session affinity or external Redis. |
| **Statistical Scope** | Standard Passing + Rushing metrics | Provides a complete picture of dual-threat QBs (Lamar Jackson, Josh Allen, Jalen Hurts) beyond traditional passing yards. |
| **UI Observability** | Visual Tool Badges in Chat | Allows users and screencast evaluators to clearly see when Gemini decides to invoke an agent tool, the exact inputs, and the execution latency. |
| **Projection Logic** | Linear pace with sample size disclaimer | Transparent linear extrapolation formula with explicit warning badges for small sample sizes ($< 4$ games) and notices for completed 17-game seasons. |
| **Fuzzy Matching** | Python standard library `difflib` | Automatically catches common typos (e.g., "Pat Mahomes", "Lamar Jckson") and resolves to official names without third-party heavy dependencies. |
| **Cloud Run Sizing** | 1 vCPU, 1GiB RAM, min-instances=0, max-instances=2 | Keeps Google Cloud hosting within free tier / minimal cost footprint while ensuring sufficient headroom for Parquet parsing. |
| **Security Architecture** | Google Secret Manager (`GEMINI_API_KEY`) | Eliminates hardcoded secrets, injects keys securely at runtime via Cloud Run `--set-secrets`, and prevents accidental git commits. |

---

## 5. Edge Cases & Error Handling

1. **Player Name Typos / Incomplete Names**:
   - *Behavior*: `stats_service` normalizes names (case-insensitive, strips punctuation). If not found, it runs `difflib.get_close_matches` with cutoff `0.6`. If a close match is found, it uses the match or returns a helpful suggestion in the tool response.
2. **Unsupported Season Requested**:
   - *Behavior*: If the user requests a season outside the supported range (e.g., 1985 or 2030), the tool returns a clear error: `"Season {year} not available. Supported seasons are 2021 through 2025."`
3. **Zero Games Played**:
   - *Behavior*: If a QB was rostered or injured and played 0 games (e.g., Aaron Rodgers in 2023 after Achilles injury on snap 4), the tool explicitly reports 0 games played and aborts projection with `"Cannot calculate 17-game projection: player played 0 games in {year}."`
4. **Small Sample Size ($< 4$ Games)**:
   - *Behavior*: Returns calculated projection with `sample_size_warning: "Warning: High volatility. Projection based on a small sample size of {N} games."`
5. **Completed 17-Game Seasons**:
   - *Behavior*: If games played equals 17, projected stats equal actual stats. The tool reports `"Player already completed a full 17-game season. Projected stats match actual totals."`
6. **Gemini API Rate Limit / Quota Exceeded**:
   - *Behavior*: Catches `genai.errors.APIError` or 429 status code and responds with HTTP 503 and user-friendly advice: `"Gemini AI is temporarily busy. Please try again in a few moments."`
7. **Offline / Network Outage during nflverse Fetch**:
   - *Behavior*: Startup routine attempts to fetch latest data; if network times out or GitHub is unreachable, the system automatically falls back to bundled `data/nfl_qb_stats_2021_2025.json` to guarantee 100% demo reliability.
8. **Missing `GEMINI_API_KEY`**:
   - *Behavior*: Application logs a clear startup error warning and returns HTTP 500 on `/api/chat` instructing the administrator to configure `GEMINI_API_KEY` in Secret Manager.

---

## 6. Implementation Task Breakdown

### Phase 1: Environment & Project Setup
- [ ] Task 1.1: Verify the active Google Cloud project and ensure project directory isolation.
- [ ] Task 1.2: Create `requirements.txt` (`flask`, `google-genai`, `pandas`, `pyarrow`, `pytest`, `gunicorn`).
- [ ] Task 1.3: Create `.gitignore` to protect virtualenvs, caches, and prevent secret leaks.

### Phase 2: NFL Statistics Engine & Data Layer
- [ ] Task 2.1: Create `data/` directory with verified 2021-2025 QB season statistics JSON/Parquet fallback.
- [ ] Task 2.2: Implement `stats_service.py` to handle loading, caching, fuzzy player resolution, and season lookups.
- [ ] Task 2.3: Implement mathematical engines:
  - QB comparison logic with differential calculation.
  - 17-game projection engine with sample size guardrails.
- [ ] Task 2.4: Write comprehensive unit tests for `stats_service.py` (`tests/test_stats_service.py`).

### Phase 3: Gemini Agent & Function Calling Layer
- [ ] Task 3.1: Define Gemini Tool schemas for `get_quarterback_stats`, `compare_quarterbacks`, and `calculate_17_game_projection`.
- [ ] Task 3.2: Implement `agent_service.py` with `google-genai` SDK and function calling execution loop.
- [ ] Task 3.3: Configure system prompt strictly instructing Gemini to state seasons, cite `nflverse`, and report tool executions.
- [ ] Task 3.4: Write unit tests with mocked Gemini responses (`tests/test_agent_service.py`).

### Phase 4: Flask Backend & Web APIs
- [ ] Task 4.1: Implement `app.py` with routes `/`, `/health`, and `/api/chat`.
- [ ] Task 4.2: Implement structured error handling and security response headers (HSTS, CSP, X-Content-Type-Options).
- [ ] Task 4.3: Implement pre-flight cache warming on app startup.
- [ ] Task 4.4: Write integration tests for API endpoints (`tests/test_api.py`).

### Phase 5: Modern, Accessible Chat Frontend
- [ ] Task 5.1: Create `templates/index.html` with clean semantic HTML5 layout.
- [ ] Task 5.2: Create `static/style.css` using modern Vanilla CSS (responsive, accessible, dark/light contrast).
- [ ] Task 5.3: Create `static/app.js` with chat messaging, markdown rendering, loading states, and Visual Tool Badges.
- [ ] Task 5.4: Add quick-prompt chips for one-click demo queries during the screencast.

### Phase 6: Automated Testing & Pre-Deployment Verification
- [ ] Task 6.1: Run complete `pytest` test suite covering unit, integration, and edge cases.
- [ ] Task 6.2: Run pre-deployment validation and record the results.

### Phase 7: Docker Containerization & Cloud Run Deployment
- [ ] Task 7.1: Create production-ready `Dockerfile` (Python 3.11-slim, non-root user, gunicorn worker).
- [ ] Task 7.2: Create `.dockerignore` to prevent uploading tests and local caches to Cloud Build.
- [ ] Task 7.3: Configure Secret Manager for `GEMINI_API_KEY` and deploy `nfl-stats-agent` to Cloud Run.
- [ ] Task 7.4: Record and verify the deployed Cloud Run service URL.

### Phase 8: Post-Deployment Audits & Verification
- [ ] Task 8.1: Run post-deployment verification of live endpoints and record results in `POST-TEST.md`.
- [ ] Task 8.2: Check IAM bindings and security headers, recording results in `POST-SECURITY.md`.
- [ ] Task 8.3: Perform end-to-end smoke test on the live Cloud Run URL.
