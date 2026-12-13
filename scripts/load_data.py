"""
Load every CSV under data/ into MySQL as it comes: one table raw_<file name> per file, every column as text.
Nothing is cleaned or converted here; that is your job, in sql/staging/.

    pip install -r scripts/requirements.txt
    python scripts/load_data.py              # into localhost:3307, database analytics
    DB_URL=mysql+pymysql://user:pw@host:3306/db python scripts/load_data.py

Re-running replaces the raw tables. We run exactly this script when we test your project.
"""
import os
import re
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parent.parent
URL = os.environ.get("DB_URL", "mysql+pymysql://root:root@127.0.0.1:3307/analytics")


def table_name(path: Path) -> str:
    return "raw_" + re.sub(r"[^a-z0-9_]", "_", path.stem.lower())


def main():
    files = sorted(p for p in (ROOT / "data").rglob("*.csv"))
    if not files:
        raise SystemExit("No CSV files under data/. Unzip your dataset there first.")
    engine = create_engine(URL, future=True)
    for f in files:
        name = table_name(f)
        df = pd.read_csv(f, dtype=str, keep_default_na=False, na_values=[""])
        with engine.begin() as conn:
            conn.execute(text(f"DROP TABLE IF EXISTS `{name}`"))
        multi = "multi" if engine.dialect.name == "mysql" else None
        df.to_sql(name, engine, index=False, chunksize=2000, method=multi)
        print(f"{name}: {len(df):,} rows, {len(df.columns)} columns")


if __name__ == "__main__":
    main()
