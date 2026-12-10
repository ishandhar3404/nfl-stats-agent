# NFL Statistics Agent

An intelligent, conversational web application powered by **Gemini 2.0/2.5 Flash** and verified **nflverse** open NFL data. The agent provides accurate quarterback statistics, head-to-head comparisons, and 17-game projections with full visual tool transparency and strict security headers.

## Features
- **Quarterback Stats Lookup**: Retrieve passing, rushing, completion % and passer rating for any season (2021-2024).
- **Head-to-Head Comparison**: Compare two QBs across standard metrics with calculated differentials.
- **17-Game Projections**: Pace scaling with sample size volatility warnings for incomplete seasons.
- **Visual Tool Badges**: Real-time transparency showing tool executions, parameters, and results.
- **Cloud Run Ready**: Containerized with non-root optimizations and Secret Manager integration.

## Local Development & Testing

1. Install dependencies:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Set your Gemini API key:
   ```bash
   export GEMINI_API_KEY="your-api-key"
   ```

3. Run the Flask application:
   ```bash
   python app.py
   ```

4. Run tests:
   ```bash
   pytest
   ```
