import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# Page config
st.set_page_config(page_title="Cricket Performance Analytics", layout="wide")

# Custom CSS for Glassmorphism and Premium feel
st.markdown("""
<style>
    .stApp {
        background: radial-gradient(circle at top right, #0d1117, #161b22);
        color: #c9d1d9;
    }
    .metric-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        padding: 20px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    h1, h2, h3 {
        color: #58a6ff !important;
    }
</style>
""", unsafe_allow_html=True)

# Path setup
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DASHBOARD_DIR = os.path.join(BASE_DIR, 'dashboard')

@st.cache_data
def load_data():
    bat_df = pd.read_csv(os.path.join(DASHBOARD_DIR, 'batting_kpis.csv'))
    bowl_df = pd.read_csv(os.path.join(DASHBOARD_DIR, 'bowling_kpis.csv'))
    matchups_df = pd.read_csv(os.path.join(DASHBOARD_DIR, 'matchups.csv'))
    return bat_df, bowl_df, matchups_df

try:
    bat_df, bowl_df, matchups_df = load_data()
except Exception as e:
    st.error(f"Error loading data: {e}. Please ensure you've run the KPI engine first.")
    st.stop()

# Header
st.title("🏏 Cricket Performance Analytics")
st.markdown("---")

# Sidebar Filters
with st.sidebar:
    st.header("🔍 Filters")
    top_n = st.slider("Top N Players", 5, 50, 10)
    phase_filter = st.multiselect("Match Phase", options=bat_df['phase'].unique(), default=bat_df['phase'].unique())

# Filter data
bat_filtered = bat_df[bat_df['phase'].isin(phase_filter)]
bowl_filtered = bowl_df[bowl_df['phase'].isin(phase_filter)]

# Tabs
tab1, tab2, tab3 = st.tabs(["📊 Batting Insights", "🎯 Bowling Mastery", "⚔️ Matchups"])

with tab1:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Top Run Scorers")
        top_batters = bat_filtered.groupby('batsman')['runs_bat'].sum().sort_values(ascending=False).head(top_n).reset_index()
        fig_bat = px.bar(top_batters, x='runs_bat', y='batsman', orientation='h', 
                         color='runs_bat', color_continuous_scale='Blues',
                         labels={'runs_bat': 'Total Runs', 'batsman': 'Player'})
        fig_bat.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_bat, use_container_width=True)

    with col2:
        st.subheader("Strike Rate vs Consistency")
        st.caption("Lower SD indicates more consistent scoring per match.")
        fig_scatter = px.scatter(bat_filtered, x='strike_rate', y='consistency_sd', 
                                 size='runs_bat', color='phase', hover_name='batsman',
                                 labels={'consistency_sd': 'Consistency (SD of Runs)', 'strike_rate': 'Strike Rate'})
        fig_scatter.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_scatter, use_container_width=True)

with tab2:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Top Wicket Takers")
        top_bowlers = bowl_filtered.groupby('bowler')['wickets'].sum().sort_values(ascending=False).head(top_n).reset_index()
        fig_bowl = px.bar(top_bowlers, x='wickets', y='bowler', orientation='h',
                          color='wickets', color_continuous_scale='Reds',
                          labels={'wickets': 'Total Wickets', 'bowler': 'Player'})
        fig_bowl.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_bowl, use_container_width=True)

    with col2:
        st.subheader("Economy across Phases")
        fig_box = px.box(bowl_filtered, x='phase', y='economy', color='phase', points='all')
        fig_box.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_box, use_container_width=True)

with tab3:
    st.subheader("Batter vs Bowler Matchups")
    batter_search = st.selectbox("Select Batter", options=sorted(matchups_df['batsman'].unique()))
    
    matchup_subset = matchups_df[matchups_df['batsman'] == batter_search].sort_values(by='runs_bat', ascending=False).head(10)
    
    fig_matchup = go.Figure(data=[
        go.Bar(name='Runs', x=matchup_subset['bowler'], y=matchup_subset['runs_bat'], marker_color='#58a6ff'),
        go.Bar(name='Wickets', x=matchup_subset['bowler'], y=matchup_subset['wicket'], marker_color='#ff7b72')
    ])
    fig_matchup.update_layout(barmode='group', template="plotly_dark", 
                              paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                              title=f"Top 10 Bowlers faced by {batter_search}")
    st.plotly_chart(fig_matchup, use_container_width=True)

# Footer
st.markdown("---")
st.caption("Data source: Cricsheet (T20 JSON) | Analytics by KPI Engine")
