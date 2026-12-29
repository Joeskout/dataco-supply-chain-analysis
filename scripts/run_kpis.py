import sqlite3
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "supply_chain.db"
SQL_PATH = BASE_DIR / "sql" / "kpi_queries.sql"
OUT_DIR = BASE_DIR / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

statements = [s.strip() for s in SQL_PATH.read_text(encoding="utf-8").split(";") if s.strip()]
names = ["shipping_mode_kpis.csv", "top_categories.csv", "abc_classification.csv"]

with sqlite3.connect(DB_PATH) as conn:
    for stmt, name in zip(statements, names):
        df = pd.read_sql_query(stmt, conn)
        out_file = OUT_DIR / name
        df.to_csv(out_file, index=False)
        print(f"\n--- {name} ({len(df)} rows) ---")
        print(df.head(5).to_string(index=False))
