from fastapi import FastAPI, Depends, Query
from sqlalchemy.orm import Session
from database import get_db, Event
from sqlalchemy import func, distinct
from typing import Optional
import datetime

app = FastAPI(title="Reporting API")

@app.get("/stats")
async def get_stats(
    site_id: str = Query(..., description="Site ID to get stats for"),
    date: Optional[str] = Query(None, description="Date in YYYY-MM-DD format"),
    db: Session = Depends(get_db)
):
    # Parse date if provided
    if date:
        try:
            query_date = datetime.datetime.strptime(date, "%Y-%m-%d").date()
        except ValueError:
            return {"error": "Invalid date format. Use YYYY-MM-DD"}
    else:
        query_date = None

    # Build query
    query = db.query(Event).filter(Event.site_id == site_id)
    if query_date:
        query = query.filter(func.date(Event.timestamp) == query_date)

    # Total views (assuming event_type == 'page_view')
    total_views = query.filter(Event.event_type == 'page_view').count()

    # Unique users
    unique_users = query.with_entities(distinct(Event.user_id)).count()

    # Top paths
    path_counts = db.query(Event.path, func.count(Event.id).label('views')).filter(
        Event.site_id == site_id,
        Event.event_type == 'page_view'
    ).group_by(Event.path).order_by(func.count(Event.id).desc()).limit(3).all()

    top_paths = [{"path": path, "views": views} for path, views in path_counts]

    return {
        "site_id": site_id,
        "date": date,
        "total_views": total_views,
        "unique_users": unique_users,
        "top_paths": top_paths
    }
