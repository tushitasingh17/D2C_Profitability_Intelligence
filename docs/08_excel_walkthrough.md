# Excel Business & Financial Analysis Walkthrough (Module 4)

> **Disclaimer: SYNTHETIC DATA, NOT REAL COMPANY RESULTS.**
> Companion guide to [`excel/Velora_Excel_Analysis.xlsx`](../excel/Velora_Excel_Analysis.xlsx) (built reproducibly by [`python/build_excel.py`](../python/build_excel.py)).

---

## 1. Extract Strategy (Why Aggregated Excel Tables Instead of 145k Raw Rows)

- `data/raw/order_items.csv` contains **145,151 unique lines** (`76,188` placed orders). Loading all raw lines into `openpyxl` creates a sluggish ~40 MB workbook.
- Instead, the workbook loads **100%-coverage aggregated Excel Tables** (`tbl_monthly_ch` [72 rows], `tbl_sku` [36 rows], `tbl_city` [28 rows], `tbl_acq_ch` [5 rows], `tbl_disc` [4 rows], `tbl_rfm` [6 rows], `tbl_opex` [24 rows], plus independent `tbl_controls`) covering **all 24 months (`2024-12-01` to `2026-11-30`) — zero sampling, zero truncation, `₹0.00` reconciliation difference**.
- **Note on cached values:** Because `openpyxl` writes formula strings without running Excel's calculation engine, **open the workbook in Microsoft Excel and press `Ctrl+Alt+F9` (or save once)** so Excel populates cached values in every KPI card and chart.
- **Note on PivotTables:** `openpyxl` cannot create native binary Excel PivotTables reliably across Excel versions; see the `Checks` tab (rows 22–25) for 3 step-by-step PivotTable builds you can insert directly from the Excel Tables (`tbl_monthly_ch`, `tbl_sku`, `tbl_city`).

---

## 2. Colour Legend (Financial Modelling Standard)

| Style | Meaning |
|---|---|
| **Blue bold text + yellow fill** | Hardcoded editable input / scenario assumption (`Scenario_Model!B6:B13`) |
| **Black text** | Formula calculated on the same sheet |
| **Green text** | Cross-sheet formula link |
| **Red / Amber / Green fill** | Conditional formatting alerts & `PASS`/`FAIL` status |

---

## 3. Sheet-by-Sheet Guide (15 Tabs)

| # | Sheet | What It Answers | Key Live Formula Logic (Plain English) |
|---:|---|---|---|
| 1 | `README` | How to navigate the workbook safely | Disclaimer, extract note, colour legend, tab guide |
| 2 | `Raw_Monthly_Ch` | Clean 24m × 3 channel base table | 72 rows (`tbl_monthly_ch`), deduped from `data/raw/` |
| 3 | `Raw_SKU` | Clean 36-SKU profitability + stock/defect inputs | `tbl_sku`, pre-sorted by CM3 desc |
| 4 | `Raw_Segments` | City, Acq Channel, Discount, RFM, OpEx & Controls | 6 Excel Tables (`tbl_city` … `tbl_controls`) |
| 5 | `KPI_Calc` | Order-to-Operating-Profit P&L engine (72 rows) | `(Gross−GST)−Ret/RTO = Net Rev` → `−Net COGS = GP` → `−Fees−Ship−Pkg−PG = CM2` → `−Mkt = CM3` → `−Allocated Fixed = Op Profit`. Allocates monthly Fixed OpEx via `INDEX/MATCH` × channel's share of monthly Net Rev! |
| 6 | `Executive_Summary` | *"Is Velora profitable or just growing?"* | Live KPI cards, `=IF(AND(...))` Verdict banner, Year 1 vs Year 2 P&L bridge (`SUMIF`), 3-channel economics + Bar Chart |
| 7 | `Revenue_Analysis` | *"What drove the +32% YoY growth?"* | 24-month `SUMIF` series, MoM %, YoY %, and exact **Volume vs AOV Decomposition**: `Volume Impact = (Orders_Y2 − Orders_Y1) × AOV_Y1`; `AOV Impact = Orders_Y2 × (AOV_Y2 − AOV_Y1)` |
| 8 | `Product_Profitability` | *Q2 & Q12: Which SKUs win, bleed, or need action?* | `RANK()` on CM3, running `SUM($K$5:K5)` for Pareto cumulative %, `Top 80%` flag, nested `IF()` Action Flag (`Reprice / Cap Promo`, `Fix Defect`, `Discontinue`, `Promote + Fix Stockout`, `Promote / Scale`), Pareto Bar+Line Chart |
| 9 | `Customer_Analysis` | *"How healthy is repeat buying & customer base?"* | New vs Returning order mix (`SUMIF`), 6 RFM segments across all `40,000` customers, Mature ≥180d Repeat Rate, CM2 by segment chart |
| 10 | `Marketing_Analysis` | *Q3, Q4, Q10: Is Meta profitable after costs?* | Compares **Platform ROAS**, **DB Attr ROAS**, **Order-1 POAS**, **Cohort POAS**, **O1 CM3** + amber Attribution vs Incrementality warning box |
| 11 | `Discount_Analysis` | *Q8: Do heavy discounts bring worse buyers?* | 4 first-order discount bands (`Full 0%`, `Light 1–15%`, `Med 16–24%`, `Heavy 25%+`), `SUMPRODUCT` weighted avg disc %, repeat rate, return rate, Net CLV + Bar Chart |
| 12 | `Geography_Analysis` | *Q7: High-revenue cities with poor margins?* | 28 standardised Indian cities, ColorScale on `CM3 %`, `=IF(AND(GrossRev>=18L, CM3%<14%), "High Rev / Low CM3!", ...)` |
| 13 | `Break_Even` | *"How many orders/month to cover fixed costs?"* | `Fixed/mo ÷ CM3/Order` and `Fixed/mo ÷ CM3%` (for Y1, Y2, 24m!), Margin of Safety %, 10-step curve + Line Chart |
| 14 | `Scenario_Model` | *Q9 & Q10: What-if levers & sensitivity?* | Editable blue inputs (`Shipping Δ`, `Discount Δ`, `Return Δ`, `RTO Δ`, `COGS Δ`, `Meta→Google Shift ₹`, `Diminishing-Returns Haircut %`, `Fixed Δ`), Base vs Scenario P&L, **5×5 Shipping × Discount sensitivity grid**, 6 named strategic scenarios |
| 15 | `Checks` | *"Do Excel totals match `data/raw`?"* | 16 reconciliation checks using `=IF(ABS(Diff)<=tol, "PASS", "FAIL")` + manual PivotTable instructions |

---

## 4. Classic Formula Note (`INDEX/MATCH` vs `XLOOKUP`)

The workbook uses classic **Excel 2016/2019/365-compatible** functions (`INDEX/MATCH`, `SUMIF`, `IFERROR`, `SUMPRODUCT`, `RANK`) rather than `XLOOKUP` because `openpyxl` requires `_xlfn.` prefixes for newer Excel functions that can trigger `#NAME?` in older versions or spreadsheet viewers. In Microsoft 365 Excel, `XLOOKUP(A5, Raw_Segments!$A$65:$A$88, Raw_Segments!$B$65:$B$88, 0)` achieves the same lookup cleanly as our `INDEX/MATCH`.

---

## 5. Five Core Formulas to Explain in an Interview

1. **Monthly Fixed Cost Allocation (`KPI_Calc!W5`):**
   `INDEX(Raw_Segments!$B$65:$B$88, MATCH(A5, Raw_Segments!$A$65:$A$88, 0)) * (K5 / SUMIF($A$5:$A$76, A5, $K$5:$K$76))`
   *Why:* Looks up the month's total fixed cost, then allocates it to each channel proportional to its share of that month's Net Revenue so monthly Operating Profit ties exactly.
2. **Cumulative Pareto % (`Product_Profitability!O5`):**
   `SUM($K$5:K5) / $K$41` *(sorted descending by CM3)*
   *Why:* Anchoring `$K$5` creates an expanding running sum as you copy down, dividing by total SKU CM3 (`$K$41`) to spot the ~20% of SKUs generating ~66–80% of profit.
3. **Volume vs AOV Decomposition (`Revenue_Analysis!E32:E33`):**
   - Volume effect: `(C32 - B32) * B33` (`ΔOrders × AOV_Y1`)
   - AOV effect: `C32 * (C33 - B33)` (`Orders_Y2 × ΔAOV`)
   *Why:* Together they sum **exactly** to total Gross Revenue change (`ΔRev`), separating order-count growth from basket-size/price changes!
4. **Weighted Average Discount % (`Discount_Analysis!D9`):**
   `SUMPRODUCT(B5:B8, D5:D8) / B9`
   *Why:* Never take a simple `AVERAGE()` across unequal customer groups — `SUMPRODUCT` weights each band's discount % by its customer count.
5. **Reconciliation Audit Guardrail (`Checks!E5`):**
   `IF(ABS(B5 - C5) <= 0.05, "PASS", "FAIL")`
   *Why:* Floating-point math can leave `0.00001` residuals; `ABS(diff) <= tolerance` catches real bugs while avoiding false alarms.

---

## 6. Hands-On Practice (Rebuild Yourself!)

1. Recreate the **Monthly × Channel PivotTable** on a new tab using `Raw_Monthly_Ch` (`tbl_monthly_ch`), add a **Year Slicer**, and compare Website vs Marketplace vs Quick-Commerce growth.
2. Rewrite `KPI_Calc!W5` using `XLOOKUP` (if on Excel 365) and verify the total in `W77` stays identical to `Raw_Segments!L73`.
3. On `Scenario_Model`, type `+10%` in `B6` (Shipping hike) and observe `Op Profit` change — then reset to `0%` and test `−3%` Discount Cap (`B7`).
4. Rebuild the **Pareto Chart** on `Product_Profitability` manually for just the **Top 15 SKUs** using Insert → Combo Chart (Clustered Column + Line on Secondary Axis).
5. Try breaking `Checks`: temporarily delete one row from `Raw_SKU` and confirm `Checks!E14` turns **red `FAIL`** (then press `Ctrl+Z`!).
