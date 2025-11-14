# Website Analytics Backend Service

This project implements a backend service for capturing website analytics events with high performance ingestion, asynchronous processing, and reporting capabilities.

## Architecture

### Overview
The system consists of three services:
1. **Ingestion API**: Fast API for receiving events, validates and queues them asynchronously.
2. **Processor**: Background worker that processes queued events and writes to database.
3. **Reporting API**: API for querying aggregated analytics data.

### Asynchronous Processing
To ensure the ingestion endpoint is extremely fast and doesn't block on database writes, we use SQLite as a simple queue:
- Ingestion API pushes events to SQLite table (INSERT).
- Processor pulls events from SQLite (SELECT) and processes them in the background.
- This decouples ingestion from processing, allowing immediate response to clients.

Why SQLite? It's simple, file-based, no external dependencies, and sufficient for this demo.

## Database Schema

### Events Table
```
id (INTEGER, PRIMARY KEY)
site_id (VARCHAR, INDEXED, NOT NULL)
event_type (VARCHAR, NOT NULL)
path (VARCHAR)
user_id (VARCHAR, INDEXED)
timestamp (DATETIME, NOT NULL, DEFAULT UTC NOW)
```

## Setup Instructions

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```



3. **Initialize Database**:
   The database (SQLite) is created automatically when running the services.

4. **Run Services**:
   - Ingestion API: `uvicorn ingestion:app --host 0.0.0.0 --port 8000`
   - Processor: `python processor.py`
   - Reporting API: `uvicorn reporting:app --host 0.0.0.0 --port 8001`

## API Usage

### Ingest Event
```bash
curl -X POST "http://localhost:8000/event" \
     -H "Content-Type: application/json" \
     -d '{
       "site_id": "site-abc-123",
       "event_type": "page_view",
       "path": "/pricing",
       "user_id": "user-xyz-789",
       "timestamp": "2025-11-12T19:30:01Z"
     }'
```

### Get Stats
```bash
curl "http://localhost:8001/stats?site_id=site-abc-123&date=2025-11-12"
# TJRA-Retail
