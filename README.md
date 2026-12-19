# Velora Beauty: D2C Business Intelligence & Profitability Engine

> **Disclaimer: SYNTHETIC DATA, NOT REAL COMPANY RESULTS.**
> Velora Beauty is a fictional Indian D2C skincare and personal-care brand. All datasets, metrics, findings, and financial figures created in this repository are simulated for learning and portfolio demonstration purposes only.

## Project Pitch

Velora Beauty sells skincare (cleansers, serums, moisturizers, sunscreens, toners) to Gen Z and millennial consumers across India via its own website, marketplaces, and quick-commerce platforms. Revenue is growing month over month, yet rising CAC, heavy discounting, thin-margin bestsellers, inconsistent repeat buying, and returns/RTO/logistics costs are eroding profitability—and management has no single source of truth.

**Central Question:**
*"Where is the business making money, where is it losing money, why, and what should management do next?"*

## Planned Components

1. **Excel** — Business & financial analysis, pivots, profitability build-up, break-even, scenario model (`excel/`)
2. **SQL** — Relational database, analytical views, and business-question query repository (`sql/`)
3. **Python** — Data cleaning, EDA, anomaly investigation, cohort & statistical analysis (`python/`)
4. **Machine Learning** — Future customer contribution-profit prediction benchmarked against simple baselines (`ml/`)
5. **Power BI** — 6-page management dashboard blueprint, star schema, DAX measures, theme, and build guide (`powerbi/`)
6. **Business Strategy** — Executive profitability report, recommendations, and scenario analysis (`reports/`)

## Current Status

- **Stage:** Module 0 — Kick-off & repository skeleton complete.
- **Next step:** Awaiting approval to proceed to Module 1 (Business Model & KPI Definitions).
- See [PROJECT_STATE.md](PROJECT_STATE.md) for the live 11-stage checklist and [docs/decision_log.md](docs/decision_log.md) for logged decisions.

## Repository Structure

```text
.
├── README.md
├── PROJECT_STATE.md        # Running state tracker across Modules 0–10
├── requirements.txt        # Python dependencies (pinned as modules are built)
├── docs/                   # Business model, KPIs, schema, validation, reports, interview prep
│   ├── decision_log.md     # Decision, alternatives, and rationale log
│   └── _answer_key.md      # Planted patterns (populated in Module 3 — do not peek early)
├── data/
│   ├── raw/                # Generated synthetic CSVs (Module 3)
│   └── processed/          # Cleaned datasets (Module 6)
├── excel/                  # Excel profitability & scenario workbook (Module 4)
├── sql/                    # Schema, views, loader, queries (Modules 2 & 5)
├── python/                 # Generator, validator, notebooks, KPI utils (Modules 3 & 6)
├── ml/                     # Feature pipeline, baselines, models, evaluation (Module 7)
├── powerbi/                # Star schema, DAX, wireframes, build guide, theme (Module 8)
└── reports/                # Final profitability report, briefing, figures (Modules 6 & 9)
```

*Full reproduction instructions, architecture diagram, key findings, and run order will be completed in Module 10.*
