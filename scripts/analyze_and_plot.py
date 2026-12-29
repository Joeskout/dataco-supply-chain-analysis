import sqlite3
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "supply_chain.db"
OUT_DIR = BASE_DIR / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

with sqlite3.connect(DB_PATH) as conn:
    cols = {r[1] for r in conn.execute("PRAGMA table_info(orders)").fetchall()}

    # 1. Shipping delay gap (actual vs scheduled days)
    if {"days_for_shipping_real", "days_for_shipment_scheduled"}.issubset(cols):
        delay_df = pd.read_sql_query("""
            SELECT
                shipping_mode,
                COUNT(*) AS orders_cnt,
                ROUND(AVG(days_for_shipment_scheduled), 2) AS avg_scheduled_days,
                ROUND(AVG(days_for_shipping_real), 2) AS avg_real_days,
                ROUND(AVG(days_for_shipping_real - days_for_shipment_scheduled), 2) AS avg_slip_days,
                ROUND(AVG(late_delivery_risk) * 100.0, 2) AS late_pct
            FROM orders
            GROUP BY shipping_mode
            ORDER BY late_pct DESC
        """, conn)
        delay_df.to_csv(OUT_DIR / "shipping_slippage.csv", index=False)
        print("\n--- Shipping Slippage ---")
        print(delay_df.to_string(index=False))

        plt.figure(figsize=(8, 4.5))
        x = range(len(delay_df))
        plt.bar([i - 0.18 for i in x], delay_df["avg_scheduled_days"], width=0.36, label="Scheduled days")
        plt.bar([i + 0.18 for i in x], delay_df["avg_real_days"], width=0.36, label="Actual days")
        plt.xticks(list(x), delay_df["shipping_mode"])
        plt.ylabel("Days")
        plt.title("Scheduled vs. Actual Shipping Days by Mode")
        plt.legend()
        plt.tight_layout()
        plt.savefig(OUT_DIR / "chart_shipping_slippage.png", dpi=150)
        plt.close()

    # 2. Margin % by top categories
    if {"category_name", "sales", "order_profit_per_order"}.issubset(cols):
        margin_df = pd.read_sql_query("""
            SELECT
                category_name,
                ROUND(SUM(sales), 2) AS sales,
                ROUND(SUM(order_profit_per_order), 2) AS profit,
                ROUND(SUM(order_profit_per_order) * 100.0 / NULLIF(SUM(sales), 0), 2) AS margin_pct
            FROM orders
            GROUP BY category_name
            ORDER BY sales DESC
            LIMIT 10
        """, conn)
        margin_df.to_csv(OUT_DIR / "top_category_margins.csv", index=False)
        print("\n--- Top 10 Category Margins ---")
        print(margin_df.to_string(index=False))

        plt.figure(figsize=(9, 4.8))
        plot_df = margin_df.iloc[::-1]
        plt.barh(plot_df["category_name"], plot_df["sales"] / 1e6)
        plt.xlabel("Total Sales ($ Millions)")
        plt.title("Top 10 Categories by Revenue")
        plt.tight_layout()
        plt.savefig(OUT_DIR / "chart_top_categories.png", dpi=150)
        plt.close()

    # 3. Pareto / ABC curve
    abc_path = OUT_DIR / "abc_classification.csv"
    if abc_path.exists():
        abc_df = pd.read_csv(abc_path)
        plt.figure(figsize=(8.5, 4.5))
        plt.plot(range(1, len(abc_df) + 1), abc_df["cumulative_pct"], marker="o", markersize=3)
        plt.axhline(80, linestyle="--", linewidth=1, label="80% cutoff (Class A)")
        plt.axhline(95, linestyle=":", linewidth=1, label="95% cutoff (Class B)")
        plt.xlabel("Categories (Ranked by Revenue)")
        plt.ylabel("Cumulative Revenue (%)")
        plt.title("Pareto / ABC Revenue Concentration")
        plt.legend()
        plt.tight_layout()
        plt.savefig(OUT_DIR / "chart_abc_pareto.png", dpi=150)
        plt.close()

print("\nSaved charts and tables to:", OUT_DIR)
