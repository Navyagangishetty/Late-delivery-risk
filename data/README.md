# data/

Unzip your dataset here, so the CSV files sit in `data/` (or in one folder inside it). Then, with the stack running:

    python scripts/load_data.py

Everything in this folder except this file is ignored by git. That's deliberate: we load our own copy of your data
when we run your project, so don't commit it and don't rely on anything here that the loader doesn't create.
