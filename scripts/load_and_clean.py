import re
import sqlite3
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "supply_chain.db"
TABLE_NAME = "orders"

def find_csv(data_dir: Path) -> Path:
    preferred = data_dir / "DataCoSupplyChainDataset.csv"
    if preferred.exists():
        return preferred
    csvs = sorted(data_dir.glob("*.csv"))
    if not csvs:
        raise FileNotFoundError(f"No CSV found in {data_dir}.")
    return csvs[0]

def clean_column_name(col: str) -> str:
    col = col.strip().lower().replace("%", "pct")
    return re.sub(r"[^a-z0-9]+", "_", col).strip("_")

def main():
    csv_path = find_csv(DATA_DIR)
    print(f"Loading: {csv_path.name}")
    try:
        df = pd.read_csv(csv_path, encoding="utf-8", low_memory=False)
    except UnicodeDecodeError:
        df = pd.read_csv(csv_path, encoding="latin-1", low_memory=False)

    print(f"Raw shape: {df.shape[0]:,} rows x {df.shape[1]} columns")
    df.columns = [clean_column_name(c) for c in df.columns]
    df = df.drop_duplicates()

    empty_cols = [c for c in df.columns if df[c].isna().all()]
    if empty_cols:
        df = df.drop(columns=empty_cols)
    drop_pii = [c for c in ["customer_email", "customer_password", "product_image"] if c in df.columns]
    if drop_pii:
        df = df.drop(columns=drop_pii)

    for date_col in ["order_date_dateorders", "shipping_date_dateorders"]:
        if date_col in df.columns:
            df[date_col] = pd.to_datetime(df[date_col], errors="coerce").dt.strftime("%Y-%m-%d %H:%M:%S")

    for c in df.select_dtypes(include="object").columns:
        df[c] = df[c].astype("string").str.strip()

    with sqlite3.connect(DB_PATH) as conn:
        df.to_sql(TABLE_NAME, conn, if_exists="replace", index=False)
        row_check = conn.execute(f"SELECT COUNT(*) FROM {TABLE_NAME}").fetchone()[0]

    print(f"Loaded {row_check:,} rows into {DB_PATH} (table: '{TABLE_NAME}')")

if __name__ == "__main__":
    main()
