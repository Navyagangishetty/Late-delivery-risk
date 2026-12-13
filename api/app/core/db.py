from pathlib import Path

from sqlalchemy import create_engine, text

from app.core.config import settings

engine = create_engine(settings.sqlalchemy_url, pool_pre_ping=True, future=True)


def query(sql: str, **params) -> list[dict]:
    """Run a SELECT and return rows as dicts."""
    with engine.connect() as conn:
        res = conn.execute(text(sql), params)
        return [dict(r._mapping) for r in res]


def query_file(path: str | Path, **params) -> list[dict]:
    """Run the last statement of a .sql file (e.g. one of your sql/kpi_*.sql copied into the image)."""
    sql = Path(path).read_text(encoding="utf-8")
    last = [s for s in sql.split(";") if s.strip()][-1]
    return query(last, **params)
