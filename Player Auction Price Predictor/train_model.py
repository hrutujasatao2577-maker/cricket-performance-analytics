import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.preprocessing import LabelEncoder
import joblib

def train_and_save():
    print("Loading data...")
    df = pd.DataFrame()
    try:
        df = pd.read_csv('ipl_data.csv')
    except FileNotFoundError:
        print("Dataset not found. Please run data_generator.py first.")
        return
        
    # Feature engineering for ML
    df = df.drop(['Player'], axis=1) # Name doesn't help linear ML models directly
    
    # Label encode Role
    le = LabelEncoder()
    df['Role_Encoded'] = le.fit_transform(df['Role'])
    
    # Select features and target
    X = df[['Role_Encoded', 'Age', 'Matches', 'Batting_Avg', 'Strike_Rate', 'Economy', 'Wickets']]
    y = df['Auction_Price']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Training Random Forest Regressor...")
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    predictions = model.predict(X_test)
    mae = mean_absolute_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)
    
    print(f"Mode trained successfully!")
    print(f"Mean Absolute Error: Rs. {mae:,.2f}")
    print(f"R-squared Score: {r2:.2f}")
    
    # Save the model and the label encoder
    joblib.dump(model, 'auction_model.joblib')
    joblib.dump(le, 'role_encoder.joblib')
    print("Model and Encoders saved to disk.")

if __name__ == "__main__":
    train_and_save()
