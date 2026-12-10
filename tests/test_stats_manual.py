from stats_service import StatsService
import os

def test_stats_service():
    print("Initializing StatsService...")
    service = StatsService()
    
    if service.seasonal_stats.empty:
        print("FAIL: No stats loaded.")
        return

    print(f"Total QB seasons loaded: {len(service.seasonal_stats)}")

    # Test fuzzy matching
    print("\nTesting fuzzy matching...")
    test_names = ["Pat Mahomes", "Lamar Jckson", "Josh Alen"]
    for name in test_names:
        resolved = service.resolve_player_name(name)
        print(f"'{name}' -> '{resolved}'")

    # Test stat retrieval
    print("\nTesting stat retrieval for Patrick Mahomes in 2023...")
    stats = service.get_qb_stats("Patrick Mahomes", 2023)
    if stats['status'] == 'success':
        print(f"Success: {stats['player_name']} - {stats['passing_yards']} yds, {stats['passing_tds']} TDs")
    else:
        print(f"Error: {stats['error']}")

    # Test comparison
    print("\nTesting comparison: Josh Allen vs Lamar Jackson (2024)...")
    comp = service.compare_qbs("Josh Allen", "Lamar Jackson", 2024)
    if comp['status'] == 'success':
        print(f"Success: Diff Passing Yards: {comp['differentials']['passing_yards']}")
    else:
        print(f"Error: {comp['error']}")

    # Test projection
    print("\nTesting projection: C.J. Stroud (2023)...")
    proj = service.calculate_projection("C.J. Stroud", 2023)
    if proj['status'] == 'success':
        print(f"Success: Projected Passing Yards: {proj['projected_17_game_stats']['passing_yards']}")
        print(f"Season Status: {proj['season_status']}")
    else:
        print(f"Error: {proj['error']}")

if __name__ == "__main__":
    test_stats_service()
