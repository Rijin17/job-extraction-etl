-- 1. Sources: Where the data comes from (e.g., "Remotive", "The Muse")
CREATE TABLE IF NOT EXISTS sources (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    url VARCHAR(255),
    type VARCHAR(50) -- 'api', 'rss', 'scraper'
);

-- 2. Jobs: The actual job postings
CREATE TABLE IF NOT EXISTS jobs (
    id SERIAL PRIMARY KEY,
    source_id INTEGER REFERENCES sources(id),
    source_job_id VARCHAR(255) NOT NULL, -- The ID given by the job board (critical for avoiding duplicates)
    title VARCHAR(255) NOT NULL,
    company VARCHAR(255),
    location VARCHAR(255),
    dataset_salary VARCHAR(100), -- We use 'dataset_salary' to store raw text like "$100k - $120k"
    description TEXT,
    url TEXT UNIQUE NOT NULL,
    posted_at TIMESTAMP,
    last_seen_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- When we last saw this job live
    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- When we first found it
    raw_payload JSONB, -- The full original data for debugging
    UNIQUE (source_id, source_job_id) -- Ensure we don't save the same job twice from the same source
);

-- 3. Ingestion Logs: Keeping a diary of what our code does
CREATE TABLE IF NOT EXISTS ingestion_logs (
    id SERIAL PRIMARY KEY,
    run_id UUID NOT NULL, -- A unique ID for each time the script runs
    source_id INTEGER REFERENCES sources(id),
    status VARCHAR(50), -- 'success', 'failed'
    records_fetched INTEGER DEFAULT 0,
    records_inserted INTEGER DEFAULT 0,
    records_updated INTEGER DEFAULT 0,
    error_message TEXT,
    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP
);

-- Seed initial sources
INSERT INTO sources (name, url, type) VALUES 
('Remotive', 'https://remotive.com/api/remote-jobs', 'api'),
('The Muse', 'https://www.themuse.com/api/public/jobs', 'api')
ON CONFLICT (name) DO NOTHING;
