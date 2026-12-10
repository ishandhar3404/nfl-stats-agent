import os
import logging
from flask import Flask, request, jsonify, render_template
from stats_service import StatsService
from agent_service import AgentService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Initialize Services
stats_service = StatsService()
agent_service = AgentService(stats_service)

@app.after_request
def add_security_headers(response):
    """Add security headers to every response."""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; style-src 'self' https://fonts.googleapis.com; font-src https://fonts.gstatic.com;"
    return response

@app.route('/')
def index():
    """Serve the chat interface."""
    return render_template('index.html')

@app.route('/health')
def health():
    """Health check endpoint for Cloud Run."""
    status = {
        "status": "healthy",
        "service": "nfl-stats-agent",
        "gemini_configured": bool(agent_service.api_key),
        "total_quarterbacks": len(stats_service.get_all_player_names()),
        "data_source": "nflverse",
        "seasons_cached": stats_service.SEASONS
    }
    return jsonify(status)

@app.route('/api/chat', methods=['POST'])
def chat():
    """Conversational chat endpoint."""
    data = request.json
    if not data or 'messages' not in data:
        return jsonify({"status": "error", "error": "Missing 'messages' in request body"}), 400

    messages = data['messages']
    logger.info(f"Received chat request with {len(messages)} messages")
    
    result = agent_service.chat(messages)
    
    if result['status'] == 'error':
        return jsonify(result), 500
        
    return jsonify(result)

if __name__ == '__main__':
    # Cloud Run requires listening on PORT environment variable
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)
