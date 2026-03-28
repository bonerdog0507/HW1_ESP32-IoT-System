import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="AIoT Dashboard", layout="wide")
st.title("AIoT System Dashboard 🌍")

DB_FILE = 'aiotdb.db'

def load_data():
    try:
        conn = sqlite3.connect(DB_FILE)
        df = pd.read_sql_query("SELECT * FROM sensors ORDER BY timestamp DESC", conn)
        conn.close()
        if not df.empty:
            df['datetime'] = pd.to_datetime(df['timestamp'], unit='s')
        return df
    except Exception as e:
        st.error(f"Error connecting to database: {e}")
        return pd.DataFrame()

df = load_data()

if df.empty:
    st.info("No data available in the database yet. Make sure the Flask server and simulator are running.")
else:
    # Sidebar Filters
    st.sidebar.header("Filters")
    device_list = df['device_id'].unique().tolist()
    device_list.insert(0, "All")
    selected_device = st.sidebar.selectbox("Select Device ID", device_list)
    
    if selected_device != "All":
        filtered_df = df[df['device_id'] == selected_device]
    else:
        filtered_df = df

    if filtered_df.empty:
        st.warning(f"No data found for device: {selected_device}")
    else:
        # 1. KPI
        st.subheader("Key Performance Indicators")
        col1, col2 = st.columns(2)
        avg_temp = filtered_df['temperature'].mean()
        avg_hum = filtered_df['humidity'].mean()
        
        col1.metric("Average Temperature", f"{avg_temp:.2f} °C")
        col2.metric("Average Humidity", f"{avg_hum:.2f} %")
        
        # 3. Charts
        st.subheader("Sensor Trends Over Time")
        chart_data = filtered_df.sort_values("timestamp")
        
        col3, col4 = st.columns(2)
        with col3:
            st.write("Temperature Over Time")
            st.line_chart(chart_data.set_index('datetime')['temperature'], use_container_width=True)
        with col4:
            st.write("Humidity Over Time")
            st.line_chart(chart_data.set_index('datetime')['humidity'], use_container_width=True)

        # 2. Table
        st.subheader("Latest Sensor Data")
        st.dataframe(filtered_df.head(50).drop(columns=['id']), use_container_width=True)

import time

st.write("---")
st.caption("🔄 Dashboard auto-updates every 5 seconds...")
time.sleep(5)
st.rerun()
