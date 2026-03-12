# admin_dashboard.py
import streamlit as st
import pandas as pd
import os
from collections import Counter
import re

PROACTIVE_LOG_PATH ="D:\\multilingual-public-health-bot(PROTOTYPE)\\fastapi_app\\queries.json"

st.set_page_config(page_title="Proactive Health Monitoring", layout="wide")
st.title("Health Authority Dashboard")

# Load queries
df = pd.read_json(PROACTIVE_LOG_PATH) if os.path.exists(PROACTIVE_LOG_PATH) else pd.DataFrame(columns=["query","response","location","source"])

# ----- All queries -----
st.subheader("All User Queries")
if not df.empty:
    st.dataframe(df[["query","response","source","location"]])
else:
    st.info("No queries logged yet.")

# ----- Alerts -----

# Define all relevant disease keywords (add/remove as needed)
disease_keywords = [
    "dengue", "डेंगू", "malaria", "मलेरिया", "covid", "कोविड", "flu", "इन्फ्लुएंजा", "chikungunya", "चिकुनगुनिया"
]
ALERT_THRESHOLD = 2

# Function finds all matched topics in a query
def get_topics(text):
    text = str(text).lower()
    return [kw for kw in disease_keywords if kw in text]

# Build (topic, location) rows for all queries
if not df.empty:
    rows = []
    for idx, row in df.iterrows():
        topics = get_topics(row["query"])
        location = str(row["location"]) if "location" in row and pd.notnull(row["location"]) else ""
        for topic in topics:
            rows.append({"query": topic, "location": location})

    alert_df = pd.DataFrame(rows)

    st.subheader("Alert Queries (Repeated)")

    if not alert_df.empty:
        # Now, group by topic and location, only show those meeting the threshold
        grouped = alert_df.groupby(["query", "location"]).size().reset_index(name="count")
        result = grouped[grouped["count"] >= ALERT_THRESHOLD]
        if not result.empty:
            st.dataframe(result[["query", "location", "count"]])
        else:
            st.info("No queries for alerts yet.")
    else:
        st.info("No queries for alerts yet.")
else:
    st.info("No queries for alerts yet.")

# ----- Top locations -----
st.subheader("Top Query Locations")
if not df.empty:
    loc_counter = Counter([str(x) for x in df['location']])
    loc_df = pd.DataFrame([{"location": k, "count": v} for k, v in loc_counter.items()])
    st.dataframe(loc_df)
