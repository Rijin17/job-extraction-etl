# Job Market ETL & BI Dashboard

A robust, production-ready ETL pipeline and Business Intelligence dashboard to aggregate job postings from multiple sources (Remotive, The Muse) into a centralized Postgres warehouse.

## 🚀 Features

*   **Multi-Source Ingestion**: Modular architecture supporting API and RSS feeds.
*   **Smart Deduplication**: "Upsert" logic tracks job updates and prevents duplicates using `(source_id, source_job_id)`.
*   **Production Logging**: Comprehensive `ingestion_logs` tracking fetches, inserts, updates, and errors per run.
*   **BI Dashboard**: Interactive Streamlit app for filtering, searching, and exporting data to CSV.
*   **Containerized**: Fully Dockerized PostgreSQL database for consistent environments.

## 🛠️ Tech Stack

*   **Language**: Python 3.9+
*   **Database**: PostgreSQL 15
*   **ETL**: Custom Python framework (`BaseSource` abstract class) with `psycopg2`
*   **Frontend**: Streamlit
*   **Ops**: Docker Compose

## ⚙️ How to Run

1.  **Start Database**:
    ```bash
    docker-compose up -d
    ```

2.  **Install Dependencies**:
    ```bash
    pip3 install -r requirements.txt
    ```

3.  **Run ETL Pipeline**:
    ```bash
    export PYTHONPATH=$PYTHONPATH:$(pwd)/src && python3 src/run_etl.py
    ```
    *Check `src/run_etl.py` to see the extraction from Remotive and The Muse.*

4.  **Launch Dashboard**:
    ```bash
    python3 -m streamlit run src/dashboard/app.py
    ```
    *Open http://localhost:8501 in your browser.*

## 📂 Architecture

*   `src/etl/base.py`: Abstract Base Class ensuring consistent connector interfaces.
*   `src/etl/ingestion.py`: Manages database connections and "Upsert" logic.
*   `src/etl/models.py`: Standardized `Job` dataclass.
*   `sql/schema.sql`: Database schema definition.
