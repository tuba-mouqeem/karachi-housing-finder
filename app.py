"""
Take-Home Exercise Starter: Karachi Housing Finder (Streamlit UI)
=================================================================
Run: streamlit run week2/day2/04_takehome_karachi_housing/app.py

REAL-WORLD PROBLEM STATEMENT:
- A Karachi property portal receives messy housing listings with inconsistent neighborhood
  names (" dha phase 6 ", "DHA-6", "gulshan"), duplicate listings, and typo prices (-2.5 Cr,
  999 Cr). Homebuyers want to pick their preferred bedrooms, sq ft, and budget and instantly
  see the closest matching homes, plus honest neighborhood and bedroom price charts.

Work order:
1. Complete Tasks 1-3 in `housing_service.py` until `pytest` passes green.
2. Complete Task 4 (the 3 honest charts + "How to read" captions) in View 3 below.
"""

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

from housing_service import (
    find_similar_homes,
    query_all_listings,
    query_area_summary,
    query_empty_areas,
    run_housing_etl,
)

BASE_DIR = Path(__file__).parent
RAW_DIR = BASE_DIR / "data" / "raw"
DB_PATH = BASE_DIR / "data" / "cleaned" / "karachi_housing.db"

st.set_page_config(page_title="Karachi Housing Finder (Take-Home)", layout="wide")
st.title("Karachi Housing Finder — Week 2 Take-Home Exercise")
st.caption(
    "Scenario: Clean 23 messy Karachi property listings into SQLite (20 clean homes), "
    "match homes by Bedrooms + Sq Ft + Budget, and build 3 honest charts with 'How to read' captions."
)

areas_raw_df = pd.read_csv(RAW_DIR / "areas.csv")
listings_raw_df = pd.read_csv(RAW_DIR / "listings_raw.csv")

# Step 1: Run student's ETL (shows a friendly TODO reminder until Task 1 is implemented)
try:
    if "housing_report" not in st.session_state or not DB_PATH.exists():
        _, initial_report = run_housing_etl(areas_raw_df, listings_raw_df, DB_PATH)
        st.session_state["housing_report"] = initial_report
    report = st.session_state["housing_report"]
    listings_df = query_all_listings(DB_PATH)
except NotImplementedError as todo_err:
    st.warning(f"**Starter TODO:** {todo_err}")
    st.info("Open `week2/day2/04_takehome_karachi_housing/housing_service.py` and follow the `# TODO` hints.")
    with st.expander("Preview Untouched Raw Data (`data/raw/`)", expanded=True):
        st.dataframe(listings_raw_df, use_container_width=True, hide_index=True)
    st.stop()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Raw Listings", report["raw_listings"])
col2.metric("Duplicates Removed", report["duplicates_removed"])
col3.metric("Bad / Outlier Prices Dropped", report["negative_prices_dropped"] + report["outlier_prices_dropped"])
col4.metric("Clean Karachi Homes", report["clean_listings"])

st.divider()

active_view = st.radio(
    "Select View:",
    options=[
        "1. Find Similar Homes (Matcher)",
        "2. Neighborhood SQL Explorer",
        "3. Honest EDA Charts (Task 4)",
        "4. Raw vs Clean ETL Audit",
    ],
    horizontal=True,
    key="takehome_housing_view",
)

if active_view == "1. Find Similar Homes (Matcher)":
    st.subheader("Pick Your Ideal Home Specs")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        target_bedrooms = st.radio("Bedrooms", options=[2, 3, 4, 5], index=1, horizontal=True, key="bed_choice")
    with c2:
        target_sqft = st.slider("Area (Sq Ft)", min_value=900, max_value=4500, value=1800, step=100, key="sqft_choice")
    with c3:
        target_price = st.slider(
            "Target Budget (PKR Crore)", min_value=1.0, max_value=12.0, value=3.8, step=0.2, key="price_choice"
        )
    with c4:
        area_options = ["All Areas"] + sorted(listings_df["area_name"].unique().tolist())
        selected_area = st.selectbox("Area Filter (optional)", area_options, key="area_filter")

    candidate_df = listings_df if selected_area == "All Areas" else listings_df[listings_df["area_name"] == selected_area]
    try:
        matches_df = find_similar_homes(
            candidate_df,
            target_bedrooms=target_bedrooms,
            target_sqft=target_sqft,
            target_price_crore=target_price,
            top_n=5,
        )
        st.dataframe(matches_df, use_container_width=True, hide_index=True)
    except NotImplementedError as todo_err:
        st.warning(f"**Starter TODO:** {todo_err}")

elif active_view == "2. Neighborhood SQL Explorer":
    st.subheader("SQLite Joins & `HAVING`")
    min_listings = st.radio("Minimum Listings (`HAVING COUNT(*) >= ?`)", options=[1, 3, 4], index=0, horizontal=True)
    try:
        st.markdown("**Active Neighborhoods (`INNER JOIN + HAVING`):**")
        st.dataframe(query_area_summary(DB_PATH, min_listings=min_listings), use_container_width=True, hide_index=True)
        st.markdown("**Neighborhoods With ZERO Listings (`LEFT JOIN + IS NULL`):**")
        st.dataframe(query_empty_areas(DB_PATH), use_container_width=True, hide_index=True)
    except NotImplementedError as todo_err:
        st.warning(f"**Starter TODO:** {todo_err}")

elif active_view == "3. Honest EDA Charts (Task 4)":
    st.subheader("Karachi Housing Market Charts")
    st.info("Complete **Task 4** below inside `app.py` to render all 3 honest charts + 'How to read' boxes!")

    # =========================================================================
    # STUDENT TASK 4 WORKSPACE (Fill in the 3 charts below!)
    # =========================================================================
    sns.set_theme(style="whitegrid")

    # TODO (Task 4a): Bar Chart 1 — Median Price (PKR Crore) by Neighborhood (start y-axis at 0!)
    
elif active_view == "3. Honest EDA Charts (Task 4)":
    st.subheader("Karachi Housing Market Charts")
    sns.set_theme(style="whitegrid")

    col_left, col_right = st.columns(2)

    # Task 4a: Bar Chart 1 — Median Price (PKR Crore) by Neighborhood (start y-axis at 0!)
    with col_left:
        median_by_area = (
            listings_df.groupby("area_name", as_index=False)["price_crore"]
            .median()
            .sort_values("price_crore", ascending=False)
        )
        fig1, ax1 = plt.subplots(figsize=(6, 4))
        sns.barplot(
            data=median_by_area,
            x="area_name",
            y="price_crore",
            hue="area_name",
            legend=False,
            ax=ax1,
        )
        ax1.set_title("Median Price by Neighborhood")
        ax1.set_xlabel("Neighborhood")
        ax1.set_ylabel("Median Price (PKR Crore)")
        ax1.set_ylim(0, median_by_area["price_crore"].max() * 1.2)
        ax1.tick_params(axis="x", rotation=20)
        for container in ax1.containers:
            ax1.bar_label(container, fmt="%.2f Cr", padding=3)
        st.pyplot(fig1)
        plt.close(fig1)
        st.info(
            "**How to read:** Taller bars show neighborhoods with higher typical (median) home prices in PKR Crore. "
            "The y-axis starts at 0 so the height differences stay honest and proportional."
        )

    # Task 4b: Bar Chart 2 — Median Price by Bedrooms (2 Bed, 3 Bed, 4 Bed, 5 Bed; start y-axis at 0!)
    with col_right:
        median_by_bed = (
            listings_df.groupby("bedrooms", as_index=False)["price_crore"]
            .median()
            .sort_values("bedrooms")
        )
        median_by_bed["bed_label"] = median_by_bed["bedrooms"].astype(int).astype(str) + " Bed"
        fig2, ax2 = plt.subplots(figsize=(6, 4))
        sns.barplot(
            data=median_by_bed,
            x="bed_label",
            y="price_crore",
            hue="bed_label",
            legend=False,
            ax=ax2,
        )
        ax2.set_title("Median Price by Bedrooms")
        ax2.set_xlabel("Bedrooms")
        ax2.set_ylabel("Median Price (PKR Crore)")
        ax2.set_ylim(0, median_by_bed["price_crore"].max() * 1.2)
        for container in ax2.containers:
            ax2.bar_label(container, fmt="%.2f Cr", padding=3)
        st.pyplot(fig2)
        plt.close(fig2)
        st.info(
            "**How to read:** Each bar shows the middle (median) asking price for homes with that number of bedrooms. "
            "Starting the y-axis at 0 prevents exaggerating price jumps."
        )

    # Task 4c: Scatter Plot 3 — Area (Sq Ft) vs Price (PKR Crore), colored by Neighborhood
    fig3, ax3 = plt.subplots(figsize=(10, 4.5))
    sns.scatterplot(
        data=listings_df,
        x="sqft",
        y="price_crore",
        hue="area_name",
        s=110,
        ax=ax3,
    )
    ax3.set_title("Home Size (Sq Ft) vs Price (PKR Crore)")
    ax3.set_xlabel("Area (Sq Ft)")
    ax3.set_ylabel("Price (PKR Crore)")
    ax3.legend(title="Neighborhood", loc="upper left")
    st.pyplot(fig3)
    plt.close(fig3)
    st.info(
        "**How to read:** Every dot is 1 home. Further right = bigger house; higher up = pricier house. "
        "Colors show which Karachi neighborhood each home belongs to."
    )

