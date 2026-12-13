"""
Run your SQL in order: every file in sql/staging/, then sql/marts/ (sorted by file name), then each sql/kpi_*.sql,
printing how many rows each KPI returns. A file may hold several statements separated by semicolons.

    python scripts/run_sql.py
    python scripts/run_sql.py --show 5        # also print the first 5 rows of each KPI

We run exactly this script, after load_data.py, when we test your project.
"""
import argparse
import os
from pathlib import Path

from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parent.parent
URL = os.environ.get("DB_URL", "mysql+pymysql://root:root@127.0.0.1:3307/analytics")


def statements(sql: str):
    return [s.strip() for s in sql.split(";") if s.strip() and not all(l.strip().startswith("--") for l in s.strip().splitlines())]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", type=int, default=0)
    a = ap.parse_args()
    engine = create_engine(URL, future=True)
    for folder in ("staging", "marts"):
        for f in sorted((ROOT / "sql" / folder).glob("*.sql")):
            with engine.begin() as conn:
                for st in statements(f.read_text(encoding="utf-8")):
                    conn.execute(text(st))
            print(f"ran {folder}/{f.name}")
    for f in sorted((ROOT / "sql").glob("kpi_*.sql")):
        with engine.connect() as conn:
            res = conn.execute(text(statements(f.read_text(encoding="utf-8"))[-1]))
            rows = res.fetchall()
            print(f"{f.name}: {len(rows)} rows, columns {list(res.keys())}")
            for r in rows[: a.show]:
                print("   ", tuple(r))


if __name__ == "__main__":
    main()
