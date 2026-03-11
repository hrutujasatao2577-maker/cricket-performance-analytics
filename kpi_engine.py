import json
import os
import pandas as pd

class KPIEngine:
    def __init__(self, raw_data_dir=None):
        if raw_data_dir is None:
            # Default to 'raw_data' in the same directory as the script
            self.raw_data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw_data')
        else:
            self.raw_data_dir = raw_data_dir

    def process_match(self, match_file):
        """
        Processes a single match JSON file and returns ball-by-ball data as a DataFrame.
        """
        with open(os.path.join(self.raw_data_dir, match_file), 'r') as f:
            data = json.load(f)
        
        match_info = data.get('info', {})
        innings = data.get('innings', [])
        registry = match_info.get('registry', {}).get('people', {})
        players_meta = match_info.get('players', {})
        
        # We need to map player names to their roles/styles if possible
        # Actually, the 'info' -> 'players' gives names, but doesn't give style.
        # However, some files have 'info' -> 'registry' or we can infer from other matches.
        # For now, let's just collect the ball data and try to get bowler style from a lookup if we build one.
        
        balls = []
        for i, inning in enumerate(innings):
            team = inning.get('team')
            for delivery_block in inning.get('overs', []):
                over_num = delivery_block.get('over')
                for ball_num, delivery in enumerate(delivery_block.get('deliveries', [])):
                    ball_data = {
                        'match_id': match_file.replace('.json', ''),
                        'date': match_info.get('dates', [''])[0],
                        'venue': match_info.get('venue', ''),
                        'inning': i + 1,
                        'batting_team': team,
                        'over': over_num,
                        'ball': ball_num + 1,
                        'batsman': delivery.get('batter'),
                        'bowler': delivery.get('bowler'),
                        'non_striker': delivery.get('non_striker'),
                        'runs_bat': delivery.get('runs', {}).get('batter', 0),
                        'runs_extras': delivery.get('runs', {}).get('extras', 0),
                        'runs_total': delivery.get('runs', {}).get('total', 0),
                        'wicket': 1 if 'wickets' in delivery else 0,
                        'wicket_player': delivery.get('wickets', [{}])[0].get('player_out') if 'wickets' in delivery else None,
                        'wicket_kind': delivery.get('wickets', [{}])[0].get('kind') if 'wickets' in delivery else None
                    }
                    # Assign Phase
                    if over_num < 6:
                        ball_data['phase'] = 'Powerplay'
                    elif over_num < 15:
                        ball_data['phase'] = 'Middle'
                    else:
                        ball_data['phase'] = 'Death'
                    
                    balls.append(ball_data)
        
        return pd.DataFrame(balls)

    def calculate_player_stats(self, df):
        """
        Calculates KPIs for players from a ball-by-ball DataFrame.
        Includes consistency (SD of runs per match).
        """
        # Batting Stats
        bat_match_stats = df.groupby(['batsman', 'match_id', 'phase']).agg({
            'runs_bat': 'sum',
            'ball': 'count'
        }).reset_index()

        bat_stats = bat_match_stats.groupby(['batsman', 'phase']).agg({
            'runs_bat': ['sum', 'std'],
            'ball': 'sum',
            'match_id': 'nunique'
        })
        
        bat_stats.columns = ['runs_bat', 'consistency_sd', 'balls_faced', 'matches']
        bat_stats['strike_rate'] = (bat_stats['runs_bat'] / bat_stats['balls_faced']) * 100
        bat_stats['consistency_sd'] = bat_stats['consistency_sd'].fillna(0) # 0 if only 1 match

        # Bowling Stats
        bowl_match_stats = df.groupby(['bowler', 'match_id', 'phase']).agg({
            'runs_total': 'sum',
            'ball': 'count',
            'wicket': 'sum'
        }).reset_index()

        bowl_stats = bowl_match_stats.groupby(['bowler', 'phase']).agg({
            'runs_total': 'sum',
            'ball': 'sum',
            'wicket': 'sum',
            'match_id': 'nunique'
        })
        
        bowl_stats.columns = ['runs_total', 'balls_bowled', 'wickets', 'matches']
        bowl_stats['economy'] = (bowl_stats['runs_total'] / (bowl_stats['balls_bowled'] / 6))
        
        return bat_stats, bowl_stats

if __name__ == "__main__":
    import glob
    engine = KPIEngine()
    # Processing 300 matches for a better sample size
    files = glob.glob(os.path.join(engine.raw_data_dir, '*.json'))[:300] 
    
    all_balls = []
    print(f"Processing {len(files)} matches...")
    for f in files:
        if 'README' in f: continue
        try:
            df = engine.process_match(os.path.basename(f))
            all_balls.append(df)
        except Exception as e:
            # print(f"Error processing {f}: {e}")
            pass
    
    if all_balls:
        master_df = pd.concat(all_balls, ignore_index=True)
        bat_stats, bowl_stats = engine.calculate_player_stats(master_df)
        
        # Exporting for Dashboard
        os.makedirs('dashboard', exist_ok=True)
        bat_stats.to_csv('dashboard/batting_kpis.csv')
        bowl_stats.to_csv('dashboard/bowling_kpis.csv')
        
        # Also export raw matchup data for advanced visualization
        matchups = master_df.groupby(['batsman', 'bowler']).agg({
            'runs_bat': 'sum',
            'ball': 'count',
            'wicket': 'sum'
        }).reset_index()
        matchups.to_csv('dashboard/matchups.csv', index=False)
        
        print("KPIs and Matchups exported to dashboard/ folder.")
