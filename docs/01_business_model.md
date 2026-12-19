# Velora Beauty — Business Model & Unit Economics

> **Disclaimer: SYNTHETIC DATA, NOT REAL COMPANY RESULTS.**
> Velora Beauty is a fictional Indian D2C skincare and personal-care brand. All figures, benchmarks, and worked examples in this document are illustrative planning assumptions designed for learning and portfolio analysis — not real company financials.

---

## 1. Brand Snapshot

- **Brand:** Velora Beauty (fictional Indian D2C skincare & personal care)
- **Target Customer:** Gen Z & Millennials (ages 18–35) across Tier-1 and Tier-2 Indian cities
- **Product Categories (5):** Cleansers, Serums, Moisturizers, Sunscreens, Toners
- **Payment Modes:** Prepaid (UPI, cards, wallets) and Cash on Delivery (COD)
- **Tax Regime:** Indian GST (standard **18% GST** assumed for skincare/cosmetics, HSN 3304; consumer list prices / MRPs are **GST-inclusive** per Indian retail law)
- **Sales Channels (3):** Own Website (D2C), Marketplaces (Amazon/Nykaa-style), Quick-Commerce (Blinkit/Zepto/Instamart-style)
- **Marketing & Acquisition Sources (4 paid + organic):** Meta (Instagram/Facebook), Google (Search/Shopping), Influencers, Affiliates, plus Organic/Direct

---

## 2. Revenue Streams & Channel Economics

Velora sells the same skincare catalog across three distinct channels. Each channel trades **margin** for **reach, speed, or customer ownership**:

| Dimension | Own Website (D2C) | Marketplaces (e.g., Nykaa/Amazon-style) | Quick-Commerce (e.g., Blinkit/Zepto-style) |
|---|---|---|---|
| **Who owns the customer relationship?** | **Velora** (full phone/email/order history for retention) | **Platform** (limited direct remarketing) | **Platform** (no direct CRM access) |
| **Commission / Platform Margin** | **0%** | ~18–25% (illustrative: 22%) | ~25–32% (illustrative: 28%) |
| **Fulfilment & Shipping** | Velora pays 3PL courier per parcel + secondary box | Platform-fulfilled / easy-ship fee per unit | Velora ships bulk stock to dark stores (low per-unit inward freight); platform does last-mile |
| **Payment Gateway Fee** | ~2% on prepaid; COD handling fee on COD | Included in platform settlement/commission | Settled B2B (0% PG fee) |
| **RTO Risk** | **High** (especially on COD in Tier-2 cities) | **Low–Moderate** (platform buyer trust & prepaid share) | **Near 0%** (B2B replenishment; consumer rarely refuses 10-min order) |
| **Customer Return Risk** | Moderate (~4–6%) | Moderate (~3–5%) | Low (~1%) |
| **Paid Marketing Burden** | **Heavy** (Velora buys cold traffic via Meta/Google/Influencers) | Moderate (in-app sponsored listings / search ads) | Moderate–High (in-app visibility, banners, promo co-funding) |
| **Primary Strategic Role** | Brand building, high-LTV repeat engine, data ownership | Trust & discovery at scale; lower order-1 CAC | Impulse replenishment (especially sunscreens & cleansers) |

*Note: Percentage ranges above are illustrative assumptions representing Indian D2C beauty economics, not audited industry reports.*

---

## 3. How Velora Makes and Loses Money (Plain English)

Think of Velora as a leaky bucket with three layers:

1. **Top Line (Looks Healthy):** Heavy Meta ads, influencer drops, festive sales (Diwali), and quick-commerce expansion push orders and Gross Merchandise Value (GMV) up **~30% YoY**.
2. **Product Margin (Still Looks Great):** Skincare costs relatively little to manufacture per bottle (say ₹210 for a ₹1,000 MRP serum), so **Gross Margin sits around 68–72%**. Founders looking only at Gross Margin assume every extra order prints money.
3. **Middle-of-P&L Leaks (Where Money Disappears):**
   - **Discounts** cut straight from the top — a 15%→30% discount reduces Net Revenue without reducing COGS or shipping by a single rupee.
   - **GST** (18% embedded in Indian MRP) belongs to the government, not Velora.
   - **Platform commissions & dark-store margins** take 22–28% on Marketplaces and Quick-Commerce.
   - **3PL shipping, packaging, and payment gateway fees** hit *every* parcel, squeezing low-AOV orders disproportionately.
   - **Customer returns** hurt doubly: skincare cannot be hygienically resold once opened, so Velora refunds the money, loses the COGS, *and* pays reverse shipping.
   - **RTO (Return to Origin)** happens when a COD buyer refuses delivery — Velora pays forward shipping, reverse shipping, packaging, and transit damage with **₹0 revenue**.
   - **Rising CAC** on paid social eats whatever margin remains. If a customer never comes back for a 2nd or 3rd order, Velora often **loses money** acquiring them.

---

## 4. Worked Example: ₹1,000 MRP Product Waterfall

### A. Single-Order Unit Economics — Website, Prepaid-Adjusted (15% Discount)

*Illustrative SKU: ₹1,000 MRP (incl. 18% GST), COGS ₹210 (ex-GST). Expected return rate = 5% (0% resalable), expected RTO rate = 8% (85% resalable), blended allocated marketing = ₹220/order.*

| Step | Line Item | Calculation / Basis | Amount (₹) | % of Placed Net Rev |
|---:|---|---|---:|---:|
| 1 | **List Price / MRP (GMV)** | Incl. 18% GST | ₹1,000.00 | — |
| 2 | Less: Discount (15%) | `15% × ₹1,000` | -₹150.00 | — |
| 3 | **Gross Revenue (Billed)** | Customer pays, incl. GST | **₹850.00** | — |
| 4 | Less: GST Output Tax (18%) | `₹850 − (₹850 ÷ 1.18)` | -₹129.66 | — |
| 5 | **Placed Net Revenue (ex-GST)** | `₹850 ÷ 1.18` *(base for %)* | **₹720.34** | **100.0%** |
| 6 | Less: COGS | Manufacturing + primary pack (ex-GST) | -₹210.00 | -29.2% |
| 7 | **= Gross Profit** | `₹720.34 − ₹210.00` | **₹510.34** | **70.8%** |
| 8 | Less: Channel / Commission Fee | Website = 0% | ₹0.00 | 0.0% |
| 9 | Less: Outbound Shipping | 3PL forward courier | -₹65.00 | -9.0% |
| 10 | Less: Secondary Packaging | Box, bubble wrap, insert card | -₹25.00 | -3.5% |
| 11 | Less: Payment Gateway Fee | `2% × ₹850` (prepaid illustrative) | -₹17.00 | -2.4% |
| 12 | Less: Expected Return Loss | `5% × (₹720.34 rev + ₹65.00 rev ship)` *(0% resalable)* | -₹39.27 | -5.5% |
| 13 | Less: Expected RTO Loss | `8% × (₹720.34 rev + ₹55.00 RTO ship − ₹178.50 resalable COGS)` | -₹47.75 | -6.6% |
| 14 | **= Pre-Marketing Contribution (CM2)** | Before ad spend | **₹316.32** | **43.9%** |
| 15 | Less: Allocated Marketing | Blended ad spend per order | -₹220.00 | -30.5% |
| 16 | **= Contribution Profit (CM3)** | **Available to cover fixed costs & profit** | **₹96.32** | **13.4%** |

> **GST Credit Note nuance:** When a customer returns an order or a parcel RTOs, Indian GST rules allow Velora to issue a Credit Note reversing the ₹129.66 tax liability, so the brand loses the **ex-GST Net Revenue (₹720.34)** rather than ₹850.00.
>
> **No double-counting check:** On a returned non-resalable unit, COGS (₹210) was *already* subtracted in Row 6 — so Row 12 deducts only the lost Net Revenue and reverse shipping, **not** COGS a second time. On an RTO unit (unopened), 85% of COGS (`₹178.50`) returns to inventory, crediting Row 13.
>
> **Reconciliation to Realised Net Revenue (Accounting Ledger):** Subtracting the expected revenue reversals (`5% × ₹720.34 + 8% × ₹720.34 = ₹93.64`) gives **Realised Net Revenue = ₹626.70**, **Realised COGS = ₹195.72** (`₹210 − 8% × ₹178.50`), **Reverse Shipping = ₹7.65**, **CM2 = ₹316.33**, and **CM3 = ₹96.33** — identical to within ₹0.01 rounding.

### B. Why Discounts Hurt Twice as Hard as You Think (15% vs 30% on Website)

Raising discount from **15% to 30%** keeps Gross Margin looking "healthy" (**64.6%**), yet flips Contribution Profit **negative**:

- Billed Gross Revenue: `₹700.00` → Net Revenue (ex-GST): `₹593.22` (`-₹127.12`)
- Gross Profit: `₹593.22 − ₹210.00 = ₹383.22` (**64.6%**)
- Post-GP Variable Costs: Shipping `₹65` + Packaging `₹25` + PG `₹14.00` + Return loss `₹32.91` + RTO loss `₹37.58` = `₹174.49`
- CM2: `₹208.73` (`35.2%`)
- Less Allocated Marketing (`₹220.00`): **Contribution Profit (CM3) = `-₹11.27` (-1.9%)**

### C. Same ₹1,000 MRP Product Across All 3 Channels (Illustrative, 15% Discount)

| Line Item (₹) | Website | Marketplace | Quick-Commerce |
|---|---:|---:|---:|
| Placed Net Revenue (ex-GST) | ₹720.34 | ₹720.34 | ₹720.34 |
| COGS | -₹210.00 | -₹210.00 | -₹210.00 |
| **Gross Profit** | **₹510.34** (70.8%) | **₹510.34** (70.8%) | **₹510.34** (70.8%) |
| Commission / Platform Fee | ₹0.00 (0%) | -₹187.00 (22% of ₹850) | -₹238.00 (28% of ₹850) |
| Fulfilment / Shipping (outbound/inward) | -₹65.00 | -₹55.00 | -₹20.00 |
| Packaging | -₹25.00 | -₹15.00 | -₹10.00 |
| Payment Gateway Fee | -₹17.00 | ₹0.00 | ₹0.00 |
| Expected Return Loss | -₹39.27 (5%) | -₹31.01 (4%) | -₹7.20 (1%) |
| Expected RTO Loss | -₹47.75 (8%) | -₹17.61 (3%) | ₹0.00 (0%) |
| **Pre-Marketing Contribution (CM2)** | **₹316.32** (43.9%) | **₹204.72** (28.4%) | **₹235.14** (32.6%) |
| Allocated Paid Marketing / Ads | -₹220.00 | -₹90.00 | -₹130.00 |
| **Contribution Profit (CM3)** | **₹96.32** (13.4%) | **₹114.72** (15.9%) | **₹105.14** (14.6%) |

*Strategic takeaway:* Website looks lowest on Order 1 **only** because Velora funds cold customer acquisition there — yet Website owns the customer for ₹0-CAC repeat orders (turning Orders 2+ into ₹316 CM2!), while Quick-Commerce promo co-funding above 15% can quickly erase its ₹105 margin.

---

## 5. Variable vs Fixed Cost Structure

| Cost Type | Examples at Velora | Behaves With Order Volume? | Used In |
|---|---|---|---|
| **Variable Costs** | COGS, discounts (contra-revenue), GST (pass-through), channel commissions, shipping & reverse logistics, packaging, PG/COD fees, damaged return/RTO write-offs, variable performance marketing (Meta/Google/Affiliates) | **Yes** — scales up/down with every order or campaign | Gross Margin, CM2, **Contribution Margin (CM3)**, Break-Even calculation |
| **Fixed Operating Costs** | Team salaries (tech, brand, ops, finance), warehouse/office rent, SaaS & analytics tools, retainers, compliance/audit fees, insurance | **No** (step-fixed in short run) — paid even if zero orders ship | **Operating Profit** = Contribution Profit − Fixed Costs |

### Why Contribution Margin Beats Gross Margin for D2C Decisions
- **Gross Margin** only asks: *"Did we sell the bottle for more than it cost to manufacture?"* (Almost always yes in skincare!)
- **Contribution Margin** asks: *"After every cost that happens because of this order and its marketing, how many rupees are left to pay salaries, rent, and profit?"*
- Scaling a negative-CM3 SKU or discount campaign **loses more money the faster it grows** — even when Gross Margin is 65%+.

---

## 6. Velora's Core Business Problems (The Brief)

1. Revenue is growing **~30%**, yet **contribution profit is declining** (margin squeeze).
2. **CAC is rising** faster than customer lifetime value.
3. **Heavy discounting** may be pulling in low-intent, low-repeat buyers.
4. Certain **bestselling SKUs** drive high revenue with razor-thin or negative contribution profit.
5. **Repeat purchases are inconsistent** across acquisition channels and cohorts.
6. **Returns, RTO, and logistics** erode margins disproportionately on COD and certain cities.
7. **No single source of truth** — marketing, ops, and finance each track different numbers.

*(Full 12 business questions are mapped to SQL, Python, ML, Excel, and Power BI in later modules.)*

---

## 7. Stakeholders & Information Needs

| Stakeholder | Core Decisions They Make | Primary Questions | KPIs They Watch First |
|---|---|---|---|
| **Founder / CEO** | Capital allocation, growth vs profitability balance, channel strategy, pricing posture | *"Are we actually profitable, or just buying revenue?"* | Net Revenue, CM3 (₹ & %), Operating Profit, Break-Even, Cohort LTV:CAC |
| **Marketing Head** | Budget shifts across Meta/Google/Influencers/Affiliates, campaign caps, promo rules | *"Which channel acquires repeat-buying, profitable customers?"* | Spend, CAC by channel, Attributed ROAS vs **Contribution-Adjusted ROAS**, Repeat Rate, Discount mix |
| **Operations Head** | Courier mix, COD verification/OTP, packaging cost, city serviceability, inventory planning | *"Where are RTO, returns, and shipping bleeding cash?"* | RTO %, Return %, Fulfilment & Shipping Cost/Order, Late Delivery %, Inventory Turnover |
| **Finance Lead** | P&L reconciliation, GST liability, unit economics guardrails, cash/working capital, scenarios | *"Do all tools tie to the ledger, and what breaks if costs rise 10%?"* | GMV→Gross→Net bridge, GST collected/credit notes, Fixed vs Variable costs, Break-Even, Sensitivity |

---

## 8. Key Assumptions Labelled

- GST rate assumed at **18%** baseline for skincare (exact SKU-level rates specified in Module 2).
- Opened skincare returns are **0% resalable** (hygiene); unopened RTO returns are **85% resalable** (15% damaged/lost).
- Channel commissions, shipping slabs, and packaging costs in Section 4 are **illustrative planning figures**; actual synthetic generator parameters will be finalised in Modules 2–3.
