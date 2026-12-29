# Data Source
- Dataset: DataCo Smart Supply Chain for Big Data Analysis (public Kaggle dataset).
- Local files: Raw `.csv`, `.zip`, and `supply_chain.db` are ignored via `.gitignore`.
- Cleaning notes: Handled `latin-1` encoding, standardized headers to `snake_case`, and dropped empty/PII-style fields (`customer_email`, `customer_password`, `product_image`) during ingestion.
