import streamlit as st
import joblib
import pandas as pd
import numpy as np
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

st.set_page_config(page_title="IPL Auction Predictor", page_icon="🏏", layout="wide")

st.title("🏏 IPL Player Auction Price Predictor")
st.markdown("Predict how much a player would sell for in the next IPL auction based on their stats!")

# Sidebar for inputs
st.sidebar.header("Player Statistics")

role = st.sidebar.selectbox("Playing Role", ['Batsman', 'Bowler', 'All-Rounder', 'Wicket-Keeper'])
age = st.sidebar.slider("Age", 18, 45, 25)
matches = st.sidebar.slider("Matches Played", 0, 250, 50)

# Conditional inputs based on role
st.sidebar.subheader("Batting Stats")
batting_avg = st.sidebar.slider("Batting Average", 0.0, 60.0, 25.0, disabled=(role == 'Bowler'))
strike_rate = st.sidebar.slider("Strike Rate", 0.0, 250.0, 130.0, disabled=(role == 'Bowler'))

st.sidebar.subheader("Bowling Stats")
economy = st.sidebar.slider("Economy Rate", 4.0, 15.0, 8.0, disabled=(role == 'Batsman'))
wickets = st.sidebar.number_input("Total Wickets", min_value=0, max_value=200, value=20, disabled=(role == 'Batsman'))

# Load model
@st.cache_resource
def load_models():
    model_path = os.path.join(BASE_DIR, 'auction_model.joblib')
    encoder_path = os.path.join(BASE_DIR, 'role_encoder.joblib')
    if os.path.exists(model_path) and os.path.exists(encoder_path):
        model = joblib.load(model_path)
        le = joblib.load(encoder_path)
        return model, le
    return None, None

model, le_role = load_models()

# Correct stats based on role disabled fields
if role == 'Bowler':
    batting_avg, strike_rate = 5.0, 60.0
elif role == 'Batsman':
    economy, wickets = 10.0, 0

st.sidebar.markdown("---")
predict_btn = st.sidebar.button("Predict Auction Price", type="primary")

# Main content area
tab1, tab2 = st.tabs(["🔮 Price Predictor", "🏏 Players by Team"])

with tab1:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.image("https://images.unsplash.com/photo-1540747913346-19e32dc3e97e?q=80&w=2605&auto=format&fit=crop", 
                 caption="Cricket Stadium", use_column_width=True)
    
    with col2:
        st.subheader("Player Summary")
        st.metric("Role", role)
        st.metric("Age", age)
        st.metric("Matches", matches)
        
        st.markdown("---")
        if predict_btn:
            if model is None:
                st.error("Model not found! Please train the model first by running `train_model.py`.")
            else:
                with st.spinner("Analyzing stats & predicting price..."):
                    input_data = pd.DataFrame([{
                        'Role': role,
                        'Age': age,
                        'Matches': matches,
                        'Batting_Avg': batting_avg,
                        'Strike_Rate': strike_rate,
                        'Economy': economy,
                        'Wickets': wickets
                    }])
                    
                    # Preprocess input
                    input_data['Role_Encoded'] = le_role.transform(input_data['Role'])
                    X_input = input_data[['Role_Encoded', 'Age', 'Matches', 'Batting_Avg', 'Strike_Rate', 'Economy', 'Wickets']]
                    
                    # Predict
                    prediction = model.predict(X_input)[0]
                    
                    # Format price in Crores/Lakhs for Indian context
                    if prediction > 10000000:
                        formatted_price = f"₹ {prediction / 10000000:.2f} Crores"
                    else:
                        formatted_price = f"₹ {prediction / 100000:.2f} Lakhs"
                        
                    st.success("Prediction Complete!")
                    
                    # Custom CSS for the price container
                    st.markdown(f"""
                    <div style="background-color: #1E3A8A; padding: 20px; border-radius: 10px; text-align: center; color: white;">
                        <h3 style="margin: 0; padding: 0; color: #E0F2FE;">Estimated Value</h3>
                        <h1 style="margin: 0; padding: 10px 0 0 0; color: #38BDF8; font-size: 2.5em;">{formatted_price}</h1>
                    </div>
                    """, unsafe_allow_html=True)
                    
        else:
            st.info("Adjust the stats in the sidebar and click 'Predict Auction Price' to see the estimate.")

with tab2:
    st.subheader("Explore T20 Players by Team")
    st.markdown("Browse current prices of established T20 stars across different franchises.")
    
    try:
        t20_path = os.path.join(BASE_DIR, "t20_players.csv")
        t20_df = pd.read_csv(t20_path)
        
        # Format the price for display
        def format_currency(price):
            if price >= 10000000:
                return f"₹ {price / 10000000:.2f} Cr"
            else:
                return f"₹ {price / 100000:.2f} L"
                
        t20_df['Display Price'] = t20_df['Price'].apply(format_currency)
        
        # UI controls layout
        control_col1, control_col2 = st.columns([1, 2])
        with control_col1:
            # Select team
            teams = sorted(t20_df['Team'].unique())
            selected_team = st.selectbox("Select Franchise", ["All Teams"] + teams)
        with control_col2:
            st.markdown("<br>", unsafe_allow_html=True)
            if selected_team != "All Teams":
                st.markdown(f"**Showing players for {selected_team}**")
        
        # Filter and display data
        if selected_team != "All Teams":
            team_data = t20_df[t20_df['Team'] == selected_team].copy()
        else:
            team_data = t20_df.copy()
            
        team_data = team_data.drop(columns=['Price']) # drop raw price
        
        # Add a premium dataframe visualizer
        st.dataframe(
            team_data,
            column_config={
                "Player": st.column_config.TextColumn("Player Name", width="medium"),
                "Team": st.column_config.TextColumn("Franchise", width="small"),
                "Role": st.column_config.TextColumn("Playing Role", width="small"),
                "Display Price": st.column_config.TextColumn("Auction Price", width="small")
            },
            hide_index=True
        )
    except FileNotFoundError:
        st.warning("T20 players data not found! Please make sure `t20_players.csv` exists.")
