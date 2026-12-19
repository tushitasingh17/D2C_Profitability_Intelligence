-- ============================================================================
-- Velora Beauty — MySQL 8.0 Create & Load Script (Module 5)
-- SYNTHETIC DATA, NOT REAL COMPANY RESULTS.
--
-- Usage (MySQL Workbench / CLI):
--   1. Run sql/schema.sql first (creates velora_bi database + 12 tables).
--   2. Recommended: run `python python/load_mysql.py --export-clean` to
--      deduplicate & standardise messy raw strings into data/processed/clean_for_mysql/
--      (preserving data/raw/ untouched per D-016), then load those clean CSVs below.
--      Alternatively, run `python python/load_mysql.py --mysql` to load directly.
--   3. Replace <REPO_ROOT> with your absolute forward-slash repo path, e.g.:
--      C:/DA_PROJECTS/D2C_Profitability_Intelligence
-- ============================================================================

USE velora_bi;

-- Enable local infile if your MySQL server permits it:
-- SET GLOBAL local_infile = 1;

-- Load in strict dependency order (no circular FK errors)
LOAD DATA LOCAL INFILE '<REPO_ROOT>/data/processed/clean_for_mysql/products.csv'
INTO TABLE products FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;

LOAD DATA LOCAL INFILE '<REPO_ROOT>/data/processed/clean_for_mysql/marketing_campaigns.csv'
INTO TABLE marketing_campaigns FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;

LOAD DATA LOCAL INFILE '<REPO_ROOT>/data/processed/clean_for_mysql/customers.csv'
INTO TABLE customers FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;

LOAD DATA LOCAL INFILE '<REPO_ROOT>/data/processed/clean_for_mysql/orders.csv'
INTO TABLE orders FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;

LOAD DATA LOCAL INFILE '<REPO_ROOT>/data/processed/clean_for_mysql/customer_acquisition.csv'
INTO TABLE customer_acquisition FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;

LOAD DATA LOCAL INFILE '<REPO_ROOT>/data/processed/clean_for_mysql/order_items.csv'
INTO TABLE order_items FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;

LOAD DATA LOCAL INFILE '<REPO_ROOT>/data/processed/clean_for_mysql/marketing_spend.csv'
INTO TABLE marketing_spend FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;

LOAD DATA LOCAL INFILE '<REPO_ROOT>/data/processed/clean_for_mysql/deliveries.csv'
INTO TABLE deliveries FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;

LOAD DATA LOCAL INFILE '<REPO_ROOT>/data/processed/clean_for_mysql/returns.csv'
INTO TABLE returns FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;

LOAD DATA LOCAL INFILE '<REPO_ROOT>/data/processed/clean_for_mysql/payment_transactions.csv'
INTO TABLE payment_transactions FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;

LOAD DATA LOCAL INFILE '<REPO_ROOT>/data/processed/clean_for_mysql/inventory.csv'
INTO TABLE inventory FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;

LOAD DATA LOCAL INFILE '<REPO_ROOT>/data/processed/clean_for_mysql/operating_costs.csv'
INTO TABLE operating_costs FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;

-- ============================================================================
-- Row-Count Verification Against Expected Clean Counts (Module 3 SEED = 42)
-- ============================================================================
SELECT 'products' AS table_name, COUNT(*) AS row_cnt, 36 AS expected_cnt FROM products
UNION ALL SELECT 'marketing_campaigns', COUNT(*), 48 FROM marketing_campaigns
UNION ALL SELECT 'customers', COUNT(*), 40000 FROM customers
UNION ALL SELECT 'customer_acquisition', COUNT(*), 40000 FROM customer_acquisition
UNION ALL SELECT 'orders', COUNT(*), 77846 FROM orders
UNION ALL SELECT 'order_items', COUNT(*), 145151 FROM order_items
UNION ALL SELECT 'marketing_spend', COUNT(*), 16176 FROM marketing_spend
UNION ALL SELECT 'deliveries', COUNT(*), 76188 FROM deliveries
UNION ALL SELECT 'returns', COUNT(*), 4649 FROM returns
UNION ALL SELECT 'payment_transactions', COUNT(*), 85594 FROM payment_transactions
UNION ALL SELECT 'inventory', COUNT(*), 2535 FROM inventory
UNION ALL SELECT 'operating_costs', COUNT(*), 264 FROM operating_costs;
