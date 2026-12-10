import pandas as pd
import os
import requests
import difflib
from typing import Optional, Dict, Any, List
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class StatsService:
    DATA_DIR = "data"
    BASE_URL = "https://github.com/nflverse/nflverse-data/releases/download/player_stats/"
    SEASONS = [2021, 2022, 2023, 2024]
    
    def __init__(self):
        self.stats_df: Optional[pd.DataFrame] = None
        self._ensure_data_dir()
        self.load_stats()

    def _ensure_data_dir(self):
        if not os.path.exists(self.DATA_DIR):
            os.makedirs(self.DATA_DIR)

    def load_stats(self):
        """Loads stats for all supported seasons, fetching from remote if missing."""
        dfs = []
        for season in self.SEASONS:
            file_path = os.path.join(self.DATA_DIR, f"player_stats_{season}.parquet")
            
            if not os.path.exists(file_path):
                url = f"{self.BASE_URL}player_stats_{season}.parquet"
                logger.info(f"Fetching data for {season} from {url}")
                try:
                    response = requests.get(url, timeout=30)
                    response.raise_for_status()
                    with open(file_path, "wb") as f:
                        f.write(response.content)
                except Exception as e:
                    logger.error(f"Failed to fetch data for {season}: {e}")
                    continue
            
            try:
                df = pd.read_parquet(file_path)
                if 'season_type' in df.columns:
                    df = df[df['season_type'] == 'REG']
                
                df = df[df['position'] == 'QB']
                df['season'] = season
                dfs.append(df)
            except Exception as e:
                logger.error(f"Error reading parquet file {file_path}: {e}")

        if dfs:
            self.stats_df = pd.concat(dfs, ignore_index=True)
            # Group by stable player identity (player_id) and season
            
            agg_dict = {
                'player_display_name': 'last',
                'player_name': 'last',
                'recent_team': 'last',
                'completions': 'sum',
                'attempts': 'sum',
                'passing_yards': 'sum',
                'passing_tds': 'sum',
                'interceptions': 'sum',
                'rushing_yards': 'sum',
                'rushing_tds': 'sum'
            }
            
            self.seasonal_stats = self.stats_df.groupby(['player_id', 'season']).agg(agg_dict).reset_index()
            
            # Use player_display_name instead of abbreviated player_name when available
            self.seasonal_stats['player_name'] = self.seasonal_stats['player_display_name'].fillna(self.seasonal_stats['player_name'])
            
            games_played = self.stats_df.groupby(['player_id', 'season']).size().reset_index(name='games_played')
            self.seasonal_stats = self.seasonal_stats.merge(games_played, on=['player_id', 'season'])
            
            # Calculate percentages and ratings
            self.seasonal_stats['completion_percentage'] = (self.seasonal_stats['completions'] / self.seasonal_stats['attempts'] * 100).round(1)
            self.seasonal_stats['passer_rating'] = self.seasonal_stats.apply(self._calculate_passer_rating, axis=1).round(1)
            
            # Correct incomplete-season labeling so missed games do not imply an incomplete season (based on season regular season max week < 18)
            reg_df = self.stats_df[self.stats_df['season_type'] == 'REG']
            max_weeks = reg_df.groupby('season')['week'].max().to_dict()
            self.seasonal_stats['is_incomplete_season'] = self.seasonal_stats['season'].map(lambda s: max_weeks.get(s, 18) < 18)
            
            logger.info(f"Loaded stats for {len(self.seasonal_stats)} quarterback seasons.")
        else:
            logger.error("No stats data loaded.")
            self.seasonal_stats = pd.DataFrame()

    def _calculate_passer_rating(self, row):
        """NFL Passer Rating Formula."""
        if row['attempts'] == 0:
            return 0.0
        
        a = ((row['completions'] / row['attempts']) - 0.3) * 5
        b = ((row['passing_yards'] / row['attempts']) - 3) * 0.25
        c = (row['passing_tds'] / row['attempts']) * 20
        d = 2.375 - ((row['interceptions'] / row['attempts']) * 25)
        
        a = max(0, min(a, 2.375))
        b = max(0, min(b, 2.375))
        c = max(0, min(c, 2.375))
        d = max(0, min(d, 2.375))
        
        return ((a + b + c + d) / 6) * 100

    def get_all_player_names(self) -> List[str]:
        if self.seasonal_stats.empty:
            return []
        return self.seasonal_stats['player_name'].unique().tolist()

    def resolve_player_name(self, name: str) -> Optional[str]:
        """Fuzzy match player name."""
        names = self.get_all_player_names()
        if not names:
            return None
        
        for n in names:
            if n.lower() == name.lower():
                return n
                
        matches = difflib.get_close_matches(name, names, n=1, cutoff=0.6)
        return matches[0] if matches else None

    def get_qb_stats(self, player_name: str, season: int) -> Dict[str, Any]:
        resolved_name = self.resolve_player_name(player_name)
        if not resolved_name:
            return {"status": "error", "error": f"Player '{player_name}' not found."}
        
        res = self.seasonal_stats[(self.seasonal_stats['player_name'] == resolved_name) & 
                                  (self.seasonal_stats['season'] == season)]
        
        if res.empty:
            return {"status": "error", "error": f"No stats found for {resolved_name} in {season}."}
        
        row = res.iloc[0]
        return {
            "status": "success",
            "player_name": row['player_name'],
            "season": int(row['season']),
            "team": row['recent_team'],
            "games_played": int(row['games_played']),
            "completions": int(row['completions']),
            "attempts": int(row['attempts']),
            "completion_percentage": float(row['completion_percentage']),
            "passing_yards": int(row['passing_yards']),
            "passing_tds": int(row['passing_tds']),
            "interceptions": int(row['interceptions']),
            "passer_rating": float(row['passer_rating']),
            "rushing_yards": int(row['rushing_yards']),
            "rushing_tds": int(row['rushing_tds']),
            "data_source": "nflverse (verified open stats)",
            "is_incomplete_season": bool(row['is_incomplete_season'])
        }

    def compare_qbs(self, player_a: str, player_b: str, season: int) -> Dict[str, Any]:
        stats_a = self.get_qb_stats(player_a, season)
        stats_b = self.get_qb_stats(player_b, season)
        
        if stats_a['status'] == 'error': return stats_a
        if stats_b['status'] == 'error': return stats_b
        
        def diff(val_a, val_b):
            return round(val_a - val_b, 2)

        return {
            "status": "success",
            "season": season,
            "data_source": "nflverse (verified open stats)",
            "player_a": stats_a,
            "player_b": stats_b,
            "differentials": {
                "passing_yards": diff(stats_a['passing_yards'], stats_b['passing_yards']),
                "passing_tds": diff(stats_a['passing_tds'], stats_b['passing_tds']),
                "interceptions": diff(stats_a['interceptions'], stats_b['interceptions']),
                "passer_rating": diff(stats_a['passer_rating'], stats_b['passer_rating']),
                "rushing_yards": diff(stats_a['rushing_yards'], stats_b['rushing_yards']),
                "rushing_tds": diff(stats_a['rushing_tds'], stats_b['rushing_tds'])
            }
        }

    def calculate_projection(self, player_name: str, season: int) -> Dict[str, Any]:
        stats = self.get_qb_stats(player_name, season)
        if stats['status'] == 'error': return stats
        
        games = stats['games_played']
        if games == 0:
            return {"status": "error", "error": f"Cannot calculate projection: {stats['player_name']} played 0 games in {season}."}
        
        pace = 17 / games
        
        def project(val):
            return int(round(val * pace))

        warning = None
        if games < 4:
            warning = f"Warning: High volatility. Projection based on a small sample size of {games} games."
        
        season_status = f"{games} of 17 games played"
        if games == 17:
            season_status = "Season complete (17 of 17 games played)"

        return {
            "status": "success",
            "player_name": stats['player_name'],
            "season": season,
            "team": stats['team'],
            "games_played": games,
            "pace_multiplier": round(pace, 3),
            "sample_size_warning": warning,
            "season_status": season_status,
            "actual_stats": {
                "passing_yards": stats['passing_yards'],
                "passing_tds": stats['passing_tds'],
                "interceptions": stats['interceptions'],
                "rushing_yards": stats['rushing_yards'],
                "rushing_tds": stats['rushing_tds']
            },
            "projected_17_game_stats": {
                "passing_yards": project(stats['passing_yards']),
                "passing_tds": project(stats['passing_tds']),
                "interceptions": project(stats['interceptions']),
                "rushing_yards": project(stats['rushing_yards']),
                "rushing_tds": project(stats['rushing_tds'])
            },
            "data_source": "nflverse (verified open stats)"
        }
