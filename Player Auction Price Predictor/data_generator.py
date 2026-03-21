import pandas as pd
import numpy as np

def generate_mock_data(num_samples=500):
    np.random.seed(42)
    roles = ['Batsman', 'Bowler', 'All-Rounder', 'Wicket-Keeper']
    
    data = {
        'Player': [f"Player_{i}" for i in range(1, num_samples + 1)],
        'Role': np.random.choice(roles, num_samples),
        'Age': np.random.randint(20, 40, num_samples),
        'Matches': np.random.randint(10, 150, num_samples),
        'Batting_Avg': np.round(np.random.uniform(10.0, 55.0, num_samples), 2),
        'Strike_Rate': np.round(np.random.uniform(100.0, 180.0, num_samples), 2),
        'Economy': np.round(np.random.uniform(6.0, 12.0, num_samples), 2),
        'Wickets': np.random.randint(0, 120, num_samples)
    }
    
    df = pd.DataFrame(data)
    
    # Adjust realistic stats based on role
    df.loc[df['Role'] == 'Bowler', 'Batting_Avg'] = np.round(df['Batting_Avg'] * 0.3, 2)
    df.loc[df['Role'] == 'Batsman', 'Wickets'] = 0
    df.loc[df['Role'] == 'Batsman', 'Economy'] = 0.0
    
    # Base Price calculation logic (mock ground truth)
    base = 1000000  # Base 10 Lakhs
    price_factors = (
        (40 - df['Age']) * 50000 + 
        df['Matches'] * 20000 +
        (df['Batting_Avg'] * 100000 * np.where(df['Role'] != 'Bowler', 1, 0)) +
        (df['Strike_Rate'] * 20000 * np.where(df['Role'] != 'Bowler', 1, 0)) +
        ((12 - df['Economy']) * 100000 * np.where(df['Role'] != 'Batsman', 1, 0)) +
        (df['Wickets'] * 30000)
    )
    
    # Add some random noise
    noise = np.random.normal(0, 500000, num_samples)
    df['Auction_Price'] = np.round(base + price_factors + noise, -5) # Round to nearest lakh
    
    # Minimum price limit
    df['Auction_Price'] = df['Auction_Price'].clip(lower=2000000)
    
    df.to_csv('ipl_data.csv', index=False)
    print("Mock dataset generated -> ipl_data.csv")

if __name__ == "__main__":
    generate_mock_data()
