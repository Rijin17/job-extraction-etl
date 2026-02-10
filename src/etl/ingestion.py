import os
import json
import psycopg2
from datetime import datetime
from typing import List
from .models import Job
from dotenv import load_dotenv

load_dotenv()

class IngestionManager:
    def __init__(self):
        self.conn = psycopg2.connect(
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT")
        )
        self.cursor = self.conn.cursor()

    def close(self):
        self.cursor.close()
        self.conn.close()

    def save_jobs(self, jobs: List[Job]):
        inserted_count = 0
        updated_count = 0

        print(f"Saving {len(jobs)} jobs to database...")

        for job in jobs:
            try:
                # UPSERT Logic:
                # 1. Try to INSERT.
                # 2. If conflict (source_id + source_job_id), DO UPDATE.
                # 3. We update 'last_seen_at' to show it's still active.
                
                query = """
                INSERT INTO jobs (
                    source_id, source_job_id, title, url, company, location, 
                    dataset_salary, description, posted_at, raw_payload, 
                    last_seen_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
                ON CONFLICT (source_id, source_job_id) 
                DO UPDATE SET
                    last_seen_at = NOW(),
                    title = EXCLUDED.title,
                    dataset_salary = EXCLUDED.dataset_salary,
                    location = EXCLUDED.location,
                    description = EXCLUDED.description,
                    raw_payload = EXCLUDED.raw_payload;
                """
                
                # We need to distinguish between Insert and Update for logging.
                # This is tricky with a single UPSERT query in Postgres without complex returns.
                # For simplicity in this portfolio project, we rely on the implicit "it works".
                # But to get accurate counts, we can check existence first (slightly slower, but clearer).
                
                self.cursor.execute(
                    "SELECT id FROM jobs WHERE source_id = %s AND source_job_id = %s",
                    (job.source_id, job.source_job_id)
                )
                exists = self.cursor.fetchone()

                self.cursor.execute(query, (
                    job.source_id,
                    job.source_job_id,
                    job.title,
                    job.url,
                    job.company,
                    job.location,
                    job.salary_raw,
                    job.description,
                    job.posted_at,
                    json.dumps(job.raw_payload) if job.raw_payload else None
                ))
                
                if exists:
                    updated_count += 1
                else:
                    inserted_count += 1

                self.conn.commit()

            except Exception as e:
                print(f"Error saving job {job.source_job_id}: {e}")
                self.conn.rollback()

        print(f"Done. Inserted: {inserted_count}, Updated: {updated_count}")
        return inserted_count, updated_count

    def log_run(self, source_id: int, status: str, fetched: int, inserted: int, updated: int, error: str = None):
        import uuid
        run_id = str(uuid.uuid4())
        
        try:
            query = """
                INSERT INTO ingestion_logs 
                (run_id, source_id, status, records_fetched, records_inserted, records_updated, error_message, start_time, end_time)
                VALUES (%s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
            """
            self.cursor.execute(query, (
                run_id, source_id, status, fetched, inserted, updated, error
            ))
            self.conn.commit()
            print(f"Logged run for Source {source_id}: {status}")
        except Exception as e:
            print(f"Failed to log run: {e}")
            self.conn.rollback()
