# Raw Synthetic Dataset Metadata — Velora Beauty

> **SYNTHETIC DATA, NOT REAL COMPANY RESULTS.**
> Every CSV in this directory is generated programmatically by [`python/generate_data.py`](../../python/generate_data.py) using `SEED = 42` for the fictional Indian D2C brand **Velora Beauty**.

- **Window:** `2024-12-01` to `2026-11-30` (24 complete calendar months)
- **Schema:** [docs/03_schema.md](../../docs/03_schema.md) | [docs/04_data_dictionary.csv](../../docs/04_data_dictionary.csv)
- **Currency:** INR (`₹`). See `docs/04_data_dictionary.md` for which columns are GST-inclusive vs ex-GST.
- **Controlled Data Quality Issues:** Exact injected anomaly counts are logged in `_dq_injection_log.json` and validated in `docs/07_validation_report.md`. Do **not** edit these raw CSVs manually — clean them in **Module 6** (`data/processed/`) and via staging in **Module 5** (MySQL 8.0 load).

## Files (12 Tables)
1. `products.csv`
2. `marketing_campaigns.csv`
3. `customers.csv`
4. `customer_acquisition.csv`
5. `orders.csv`
6. `order_items.csv`
7. `marketing_spend.csv`
8. `deliveries.csv`
9. `returns.csv`
10. `payment_transactions.csv`
11. `inventory.csv`
12. `operating_costs.csv`
