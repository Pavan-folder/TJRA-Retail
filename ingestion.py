from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3
import json
import datetime

app = FastAPI(title="Ingestion API")

# Use SQLite queue
conn = sqlite3.connect('queue.db', check_same_thread=False)
conn.execute('CREATE TABLE IF NOT EXISTS event_queue (id INTEGER PRIMARY KEY, data TEXT)')
conn.commit()

class EventRequest(BaseModel):
    site_id: str
    event_type: str
    path: str = None
    user_id: str = None
    timestamp: str

@app.post("/event")
async def ingest_event(event: EventRequest):
    # Validate required fields
    if not event.site_id or not event.event_type:
        raise HTTPException(status_code=400, detail="site_id and event_type are required")

    # Push to SQLite queue
    event_data = event.dict()
    conn.execute('INSERT INTO event_queue (data) VALUES (?)', (json.dumps(event_data),))
    conn.commit()

    return {"status": "success"}
