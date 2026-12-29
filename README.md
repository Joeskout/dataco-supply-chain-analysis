# DataCo Supply Chain Delivery & Revenue Analysis

End-to-end analysis of **180,519 order lines** from the public DataCo Smart Supply Chain dataset, covering shipping slippage, category revenue concentration (ABC / Pareto), and regional delivery delays.

[Tableau Public Dashboard](https://public.tableau.com/views/projectone_17982273508750/Dashboard1)

![Dashboard](assets/dashboard1.png)

## Key Numbers

### Shipping Mode vs. Late Delivery Rate
| Shipping Mode | Total Orders | Late Delivery (%) | Total Profit ($) |
| :--- | ---: | ---: | ---: |
| First Class | 27,814 | 95.32% | 643,121.92 |
| Second Class | 35,216 | 76.63% | 750,308.17 |
| Same Day | 9,737 | 45.74% | 203,018.43 |
| Standard Class | 107,752 | 38.07% | 2,370,454.45 |

Priority tiers have tighter scheduled windows, so small dispatch delays trigger late flags more often than Standard Class.

### Top 5 Product Categories (Class A Revenue)
| Category | Order Lines | Sales ($) | Profit ($) | Cumulative Rev. (%) | Late Delivery (%) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Fishing | 17,325 | 6,929,653.69 | 756,220.77 | 18.84% | 54.93% |
| Cleats | 24,551 | 4,431,942.78 | 494,636.92 | 30.89% | 54.97% |
| Camping & Hiking | 13,729 | 4,118,425.57 | 427,455.57 | 42.08% | 54.53% |
| Cardio Equipment | 12,487 | 3,694,843.20 | 383,011.10 | 52.13% | 54.50% |
| Women's Apparel | 21,035 | 3,147,800.00 | 350,421.03 | 60.68% | 54.56% |

The top 5 of 50 categories generate **60.68%** of total sales, with late-delivery rates clustering around **54.5–55%**.

### Regional Slippage
Late-delivery rates range from roughly **48.8%** (Canada) to **58.0%** (Central Africa), led by Central Africa (58.0%), South Asia (56.3%), and East Africa (55.9%).

## Dashboard (1200x800)
Built on four CSV extracts from `outputs/` to keep each view's grain intact:
- **Shipping Slippage** — Actual vs. scheduled shipping days by shipping mode.
- **Top Categories** — Top 10 categories by sales.
- **ABC Pareto** — Cumulative revenue curve with 80% and 95% thresholds.
- **Regional Slippage** — Late-delivery rates by region.

## Files & Pipeline
- `scripts/load_and_clean.py` — Handles `latin-1` encoding, renames columns to `snake_case`, drops duplicates/PII/empty columns, parses dates, and loads `data/supply_chain.db`.
- `sql/kpi_queries.sql` — Aggregations and `SUM() OVER` window functions for ABC classification.
- `scripts/run_kpis.py` — Executes SQL queries and exports summary CSVs to `outputs/`.
- `data/supply_chain.db` — SQLite database.
- `outputs/` — Summary extracts used for Tableau Public (`shipping_slippage`, `top_category_margins`, `abc_classification`, `regional_slippage`).
```[cite: 2, 3]

