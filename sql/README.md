# sql/

- `staging/`: one file per cleaned table, built from the `raw_*` tables. Run in file-name order, so number them
  (`01_stg_orders.sql`, `02_stg_order_lines.sql`, ...).
- `marts/`: analysis tables built from staging, also numbered.
- `kpi_<name>.sql`: one per KPI in your brief. The last statement in the file is a `SELECT` that returns exactly the
  columns your brief lists, in that order.

`python scripts/run_sql.py` runs everything in that order. MySQL 8 is the target: CTEs and window functions work.
