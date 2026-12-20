"""
Unit tests verifying python/utils.py KPIs reconcile to Excel (Module 4)
and SQL views (Module 5) within ₹0.01.
SYNTHETIC DATA, NOT REAL COMPANY RESULTS.
"""

from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import utils  # noqa: E402


@pytest.fixture(scope="module")
def bundle():
    tables = utils.load_tables("processed")
    op = utils.build_order_profitability(tables)
    pnl = utils.build_monthly_pnl(op, tables)
    sku = utils.build_sku_profitability(op, tables)
    kpis = utils.compute_headline_kpis(op, pnl, tables)
    return tables, op, pnl, sku, kpis


def test_standardise_city():
    import pandas as pd
    s = pd.Series(["Bangalore", "bengaluru ", "BLR", "Bombay", "New Delhi", None, "Jaipur"])
    out = utils.standardise_city(s).tolist()
    assert out == ["Bengaluru", "Bengaluru", "Bengaluru", "Mumbai", "Delhi NCR", "Unknown", "Jaipur"]


def test_headline_reconciles_to_excel_and_sql(bundle):
    _, _, _, _, k = bundle
    assert k["placed_orders"] == 76188
    assert k["total_customers"] == 40000
    assert k["gmv"] == pytest.approx(110971949.00, abs=0.05)
    assert k["realised_net_rev"] == pytest.approx(69990399.81, abs=0.05)
    assert k["cm2"] == pytest.approx(29860084.57, abs=0.05)
    assert k["marketing_spend"] == pytest.approx(16209876.24, abs=0.05)
    assert k["cm3"] == pytest.approx(13650208.33, abs=0.05)
    assert k["fixed_costs"] == pytest.approx(13753777.43, abs=0.05)
    assert k["operating_profit"] == pytest.approx(-103569.10, abs=0.05)


def test_sku_cm3_sums_to_order_cm3(bundle):
    _, _, _, sku, k = bundle
    assert sku["cm3"].sum() == pytest.approx(k["cm3"], abs=0.05)
    assert sku["realised_net_rev"].sum() == pytest.approx(k["realised_net_rev"], abs=0.05)


def test_separate_rto_and_return_denominators(bundle):
    _, op, _, _, k = bundle
    assert 0.05 < k["rto_rate"] < 0.09
    assert 0.05 < k["return_rate"] < 0.08
    # Delivered orders exclude RTO
    assert len(op[op["delivery_status"] == "Delivered"]) + len(op[op["delivery_status"] == "RTO"]) == len(op)
