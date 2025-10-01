import os
import pandas as pd
import streamlit as st
from supabase import create_client
from dotenv import load_dotenv

# --------------------------
# Load environment variables
# --------------------------
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# --------------------------
# Streamlit App Config
# --------------------------
st.set_page_config(page_title="NBA Rankings Dashboard", layout="wide")
st.title("🏀 NBA Player Rankings Dashboard")

# --------------------------
# Fetch data from Supabase
# --------------------------
@st.cache_data(ttl=60)
def load_data():
    resp = supabase.table("nba_rankings").select("*").order("rank").execute()
    df = pd.DataFrame(resp.data)
    return df

df = load_data()

if df.empty:
    st.warning("No data found.")
else:
    # ----------------------
    # Display full table
    # ----------------------
    st.subheader("Full Rankings Table")
    st.dataframe(df, use_container_width=True)

    # ----------------------
    # Top-N players filter
    # ----------------------
    top_n = st.slider("Show top N players", 5, len(df), 10)
    df_top = df.head(top_n)

    # ----------------------
    # Detect numeric stats for plotting
    # ----------------------
    numeric_cols = df_top.select_dtypes(include="number").columns.tolist()
    stat_cols = [c for c in numeric_cols if c not in ["rank"]]  # exclude rank for plotting

    # ----------------------
    # Bar charts for numeric stats
    # ----------------------
    for stat in stat_cols:
        st.markdown(f"### {stat}")
        st.bar_chart(df_top.set_index("player")[stat])

    # ----------------------
    # Scatter plot example (first two numeric stats after rank)
    # ----------------------
    if len(stat_cols) >= 2:
        st.markdown(f"### {stat_cols[1]} vs {stat_cols[0]}")
        st.plotly_chart(
            df_top.plot.scatter(
                x=stat_cols[1],
                y=stat_cols[0],
                c="rank",
                colormap="viridis",
                s=100,
                title=f"{stat_cols[0]} vs {stat_cols[1]} by Player"
            ).get_figure()
        )
