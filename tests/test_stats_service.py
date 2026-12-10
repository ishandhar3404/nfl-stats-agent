import pytest
from stats_service import StatsService

@pytest.fixture(scope="module")
def stats_service():
    return StatsService()

def test_stats_loaded(stats_service):
    assert not stats_service.seasonal_stats.empty, "Seasonal stats should not be empty"

def test_resolve_player_name(stats_service):
    resolved = stats_service.resolve_player_name("Pat Mahomes")
    assert resolved is not None
    assert "Mahomes" in resolved

def test_get_qb_stats(stats_service):
    stats = stats_service.get_qb_stats("Patrick Mahomes", 2023)
    assert stats["status"] == "success"
    assert stats["player_name"] == "Patrick Mahomes"
    assert stats["season"] == 2023
    assert "passing_yards" in stats
    assert "passer_rating" in stats

def test_compare_qbs(stats_service):
    comp = stats_service.compare_qbs("Patrick Mahomes", "Josh Allen", 2023)
    assert comp["status"] == "success"
    assert "differentials" in comp
    assert "passing_yards" in comp["differentials"]

def test_calculate_projection(stats_service):
    proj = stats_service.calculate_projection("Patrick Mahomes", 2023)
    assert proj["status"] == "success"
    assert "projected_17_game_stats" in proj
    assert "pace_multiplier" in proj
