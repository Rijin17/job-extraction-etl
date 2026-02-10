from etl.remotive import RemotiveSource
from etl.themuse import TheMuseSource
from etl.ingestion import IngestionManager

def main():
    manager = IngestionManager()
    
    # 1. Get Source ID for Remotive (Assuming ID=1 based on our SQL seed)
    # Ideally we'd fetch this from DB by name, but hardcoding for simplicity of Portfolio v1
    REMOTIVE_SOURCE_ID = 1

    # 2. Process Remotive
    print("--- Processing Remotive ---")
    try:
        remotive = RemotiveSource(source_id=1)
        remotive_jobs = remotive.fetch_jobs(limit=5)
        inserted, updated = manager.save_jobs(remotive_jobs)
        manager.log_run(source_id=1, status="success", fetched=len(remotive_jobs), inserted=inserted, updated=updated)
    except Exception as e:
        print(f"Remotive failed: {e}")
        manager.log_run(source_id=1, status="failed", fetched=0, inserted=0, updated=0, error=str(e))
    
    # 3. Process The Muse
    print("\n--- Processing The Muse ---")
    try:
        themuse = TheMuseSource(source_id=2) 
        themuse_jobs = themuse.fetch_jobs(limit=5)
        inserted, updated = manager.save_jobs(themuse_jobs)
        manager.log_run(source_id=2, status="success", fetched=len(themuse_jobs), inserted=inserted, updated=updated)
    except Exception as e:
        print(f"The Muse failed: {e}")
        manager.log_run(source_id=2, status="failed", fetched=0, inserted=0, updated=0, error=str(e))
    
    # 4. Cleanup
    manager.close()

if __name__ == "__main__":
    main()
