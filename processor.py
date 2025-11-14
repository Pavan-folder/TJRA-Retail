import sqlite3
import json
import time
from database import SessionLocal, Event
from sqlalchemy.orm import sessionmaker
import datetime

conn = sqlite3.connect('queue.db', check_same_thread=False)

def process_events():
    while True:
        # Pop event from SQLite queue
        cursor = conn.cursor()
        cursor.execute('SELECT id, data FROM event_queue ORDER BY id LIMIT 1')
        row = cursor.fetchone()
        if row:
            event_id, event_data = row
            event_dict = json.loads(event_data)
            # Insert into DB
            db = SessionLocal()
            try:
                event = Event(
                    site_id=event_dict['site_id'],
                    event_type=event_dict['event_type'],
                    path=event_dict.get('path'),
                    user_id=event_dict.get('user_id'),
                    timestamp=datetime.datetime.fromisoformat(event_dict['timestamp'].replace('Z', '+00:00'))
                )
                db.add(event)
                db.commit()
                # Remove from queue
                conn.execute('DELETE FROM event_queue WHERE id = ?', (event_id,))
                conn.commit()
                print(f"Processed event: {event_dict}")
            except Exception as e:
                print(f"Error processing event: {e}")
                db.rollback()
            finally:
                db.close()
        else:
            time.sleep(1)  # Wait if no events

if __name__ == "__main__":
    process_events()
