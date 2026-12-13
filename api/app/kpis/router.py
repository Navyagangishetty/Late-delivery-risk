"""
Example only: shows the pattern for a KPI endpoint that returns the rows of a SQL query.
Replace it with your own KPI endpoints (see your contract.json).
"""
from fastapi import APIRouter

from app.core.db import query
from app.core.responses import ok

router = APIRouter(prefix="/example", tags=["example"])


@router.get("/tables")
def tables():
    """The tables currently in the database, with row counts."""
    rows = query("SELECT table_name AS table_name, table_rows AS approx_rows FROM information_schema.tables "
                 "WHERE table_schema = DATABASE() ORDER BY table_name")
    return ok(rows)
