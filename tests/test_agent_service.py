import pytest
from unittest.mock import MagicMock
from agent_service import AgentService
from stats_service import StatsService

def test_execute_tool():
    stats_service = StatsService()
    agent_service = AgentService(stats_service)

    # Mock function call object
    mock_call = MagicMock()
    mock_call.name = "get_quarterback_stats"
    mock_call.args = {"player_name": "Patrick Mahomes", "season": 2023}

    result = agent_service._execute_tool(mock_call)
    assert result["status"] == "success"
    assert result["player_name"] == "Patrick Mahomes"
    assert result["season"] == 2023
