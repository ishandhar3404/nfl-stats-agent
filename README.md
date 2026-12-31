# NFL Stats Agent

A conversational NFL analytics application built with Python, Flask, and the Gemini API. It uses structured tool calling to query real NFL quarterback statistics and delegates calculations to Python rather than asking the language model to invent numerical results.

Developed as a Cloud Systems final project at Portland State University (December 2026).

## Features

- Look up regular-season quarterback passing and rushing statistics using nflverse data from 2021–2024.
- Compare two quarterbacks for a given season, including calculated statistical differences.
- Project a quarterback's statistics over a 17-game season, with context about incomplete seasons.
- Resolve common player-name variations with fuzzy matching.
- Display the tools the agent executes, their arguments, and their reported status.
- Package the application with Docker for deployment to Google Cloud Run.

## Architecture

```mermaid
flowchart LR
    UI["Browser chat interface"] --> API["Flask chat API"]
    API --> Agent["Gemini agent"]
    Agent --> Tools["Python statistics tools"]
    Tools --> Data["Pandas / cached nflverse data"]
    Tools --> Agent
    Agent --> API
    API --> UI
```

The agent uses Gemini to interpret natural-language requests and choose a function. The statistics service retrieves and caches nflverse data, computes the requested metrics, and passes structured results back to Gemini for presentation. The frontend renders the response and tool-call indicators.

**Stack:** Python, Flask, Gemini API (function calling), Pandas, PyArrow, JavaScript, HTML/CSS, Docker, Gunicorn, Google Cloud Run, Secret Manager, pytest.

## Getting started

### Prerequisites

- Python 3.12 (the version used in the Docker image)
- A Gemini API key
- Internet access to retrieve nflverse data

Clone the repository and install dependencies:

```bash
git clone https://github.com/ishandhar3404/nfl-stats-agent.git
cd nfl-stats-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows Git Bash use `source .venv/Scripts/activate` instead. On PowerShell use `.\.venv\Scripts\Activate.ps1`.

Set your own Gemini API key as an environment variable; do not commit it:

```bash
export GEMINI_API_KEY="your-api-key"
python app.py
```

On PowerShell, set `$env:GEMINI_API_KEY = "your-api-key"` instead.

Open [http://localhost:8080](http://localhost:8080). The configured Gemini model is defined in `agent_service.py`; if that model is unavailable to your account, select a supported Gemini model there.

Example questions:

- Compare Patrick Mahomes and Josh Allen in 2023.
- What were Lamar Jackson's passing and rushing statistics in 2024?
- Project a quarterback's statistics over a 17-game season.

## Testing

After setting the API key and installing dependencies, run:

```bash
python -m pytest
```

The tests cover data loading, player-name resolution, statistics lookup, comparisons, projections, and tool execution. Some tests require network access for nflverse data.

## Container and deployment

The Dockerfile builds a non-root Gunicorn container that listens on port 8080. For local container testing:

```bash
docker build -t nfl-stats-agent .
docker run --rm -p 8080:8080 -e GEMINI_API_KEY nfl-stats-agent
```

The course project was deployed to Google Cloud Run with its Gemini credential supplied via Secret Manager. The original deployment and test reports are retained as historical documentation, with specific infrastructure identifiers redacted. An active hosted demo is not guaranteed. Before deploying an unauthenticated public service, implement request limits and cost controls appropriate to your API quota.

## Engineering documentation

- [Design specification](SPECIFICATION.md)
- [Implementation plan](PLAN.md)
- [Post-deployment test report](POST-TEST.md)
- [Post-deployment security checks](POST-SECURITY.md)

These documents capture the original project's planned design and deployment verification, not a current certification or availability guarantee.

Data source: [nflverse](https://github.com/nflverse/nflverse-data).
