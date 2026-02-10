import streamlit as st
import pandas as pd
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

# --- Database Connection ---
def get_connection():
    return psycopg2.connect(
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT")
    )

def load_data():
    conn = get_connection()
    # Join jobs with sources to get the source name (e.g. "Remotive")
    query = """
        SELECT 
            j.title, 
            j.company, 
            j.location, 
            j.dataset_salary, 
            j.posted_at, 
            j.url,
            s.name as source
        FROM jobs j
        JOIN sources s ON j.source_id = s.id
        ORDER BY j.posted_at DESC
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def load_logs():
    conn = get_connection()
    query = """
        SELECT 
            run_id, 
            status, 
            records_fetched, 
            records_inserted, 
            start_time, 
            error_message 
        FROM ingestion_logs 
        ORDER BY start_time DESC 
        LIMIT 10
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

# --- Streamlit UI ---
st.set_page_config(page_title="Job Explorer", layout="wide")

st.title("🌍 Job Market Explorer")
st.markdown("Aggregating jobs from **Remotive** and **The Muse**.")

# Load Data
try:
    df_jobs = load_data()
    
    # --- Sidebar Filters ---
    st.sidebar.header("Filter Jobs")
    
    # Source Filter
    all_sources = df_jobs['source'].unique().tolist()
    selected_sources = st.sidebar.multiselect("Select Source", all_sources, default=all_sources)
    
    # Search Filter
    search_term = st.sidebar.text_input("Search Title or Company")
    
    # Apply Filters
    filtered_df = df_jobs[df_jobs['source'].isin(selected_sources)]
    
    if search_term:
        filtered_df = filtered_df[
            filtered_df['title'].str.contains(search_term, case=False) | 
            filtered_df['company'].str.contains(search_term, case=False)
        ]
    
    # --- Metrics ---
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Jobs Found", len(filtered_df))
    col2.metric("Active Sources", len(selected_sources))
    col3.metric("Latest Update", df_jobs['posted_at'].max().strftime('%Y-%m-%d') if not df_jobs.empty else "N/A")

    # --- Main Table ---
    st.subheader("Recent Job Postings")
    st.dataframe(
        filtered_df[['title', 'company', 'location', 'dataset_salary', 'source', 'url']],
        use_container_width=True,
        column_config={
            "url": st.column_config.LinkColumn("Apply Link")
        }
    )

    # --- Export Button ---
    st.download_button(
        label="Download as CSV",
        data=filtered_df.to_csv(index=False).encode('utf-8'),
        file_name='job_export.csv',
        mime='text/csv',
    )
    
    # --- Ops View (Logs) ---
    st.divider()
    with st.expander("🛠️ Operational Logs (Shift Report)"):
        df_logs = load_logs()
        st.dataframe(df_logs)

except Exception as e:
    st.error(f"Error connecting to database: {e}")
