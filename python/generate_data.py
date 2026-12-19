"""
Velora Beauty — Synthetic Data Generator (Module 3)
SYNTHETIC DATA, NOT REAL COMPANY RESULTS.

Generates 12 relational CSV tables into data/raw/ covering 2024-12-01 to 2026-11-30
(24 complete months) across Stages A–G, printing a sanity check after each stage.
Uses a fixed random seed for full reproducibility.
"""

from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

# =============================================================================
# CONFIG (Edit only here; keep SEED fixed for reproducible portfolio results)
# =============================================================================
SEED = 42
START_DATE = date(2024, 12, 1)
END_DATE = date(2026, 11, 30)  # 730 days, 24 complete calendar months
N_CUSTOMERS = 40_000
PRICE_HIKE_DATE = date(2026, 1, 1)

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = REPO_ROOT / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)


def make_months() -> list[date]:
    months = []
    cur = START_DATE
    while cur <= END_DATE:
        months.append(cur)
        cur = date(cur.year + (cur.month == 12), (cur.month % 12) + 1, 1)
    return months


MONTHS = make_months()
ALL_DAYS = pd.date_range(START_DATE, END_DATE, freq="D").date
DAYS_COUNT = len(ALL_DAYS)
MONTH_INDEX = {m: i for i, m in enumerate(MONTHS)}


def month_start(d: date) -> date:
    return date(d.year, d.month, 1)


def round2(arr):
    return np.round(arr, 2)


# =============================================================================
# STAGE A — Reference Tables: Products, Marketing Campaigns, City Master
# =============================================================================
def stage_a_reference(rng: np.random.Generator):
    print("\n=== STAGE A: Reference Tables ===")

    # (id, sku, name, cat, sub_cat, pack, mrp_current, mrp_pre_hike, cost, weight_g, launch, base_wt, role)
    sku_specs = [
        # Serums (9) — hero profit engines + mid-2025 pump defect SKU
        ("SKU001", "VLR-SER-VITC-30", "GlowBoost 10% Vitamin C Serum 30ml", "Serums", "Brightening Serum", 30, 949.00, 899.00, 155.00, 105, "2024-01-15", 8.8, "hero"),
        ("SKU002", "VLR-SER-NIAC-30", "ClearPore 10% Niacinamide Serum 30ml", "Serums", "Pore Control Serum", 30, 749.00, 749.00, 130.00, 100, "2024-01-15", 7.8, "hero"),
        ("SKU003", "VLR-SER-CERM-30", "BarrierFix 2% Ceramide + HA Serum 30ml", "Serums", "Repair Serum", 30, 999.00, 999.00, 172.00, 108, "2024-02-01", 6.5, "hero"),
        ("SKU004", "VLR-SER-HYAL-30", "HydroDew 2% Hyaluronic Acid Serum 30ml", "Serums", "Hydrating Serum", 30, 799.00, 799.00, 140.00, 100, "2024-02-01", 5.2, "hero"),
        ("SKU005", "VLR-SER-PEPT-30", "PeptideLift Firming Serum 30ml", "Serums", "Anti-Aging Serum", 30, 1299.00, 1299.00, 218.00, 115, "2025-03-01", 4.6, "hero"),
        ("SKU006", "VLR-SER-RETN-30", "NightGlow 0.3% Retinol Serum 30ml", "Serums", "Treatment Serum", 30, 1099.00, 1099.00, 192.00, 112, "2024-03-10", 3.4, "defect"),
        ("SKU007", "VLR-SER-AZEL-30", "CalmDrop Azelaic 10% Serum 30ml", "Serums", "Soothing Serum", 30, 849.00, 849.00, 155.00, 102, "2024-04-01", 2.6, "core"),
        ("SKU008", "VLR-SER-EYE-15", "BrightEye Peptide Under-Eye Serum 15ml", "Serums", "Eye Serum", 15, 649.00, 649.00, 128.00, 80, "2024-05-01", 1.9, "core"),
        ("SKU009", "VLR-SER-ARBT-30", "AlphaClear 2% Alpha Arbutin Serum 30ml", "Serums", "Brightening Serum", 30, 949.00, 949.00, 168.00, 105, "2025-07-01", 2.8, "core"),
        # Sunscreens (7) — hero stockout + high-vol thin/neg promo SKUs
        ("SKU010", "VLR-SUN-AQUA-50", "AquaShield Gel Sunscreen SPF 50 50g", "Sunscreens", "Gel Sunscreen", 50, 749.00, 699.00, 155.00, 110, "2024-01-15", 8.2, "hero_stockout"),
        ("SKU011", "VLR-SUN-TINT-50", "MatteVelvet Tinted Sunscreen SPF 50 50g", "Sunscreens", "Tinted Sunscreen", 50, 799.00, 799.00, 182.00, 115, "2024-03-01", 4.4, "core"),
        ("SKU012", "VLR-SUN-LOTN-100", "DailyRay Lotion Sunscreen SPF 40 100g", "Sunscreens", "Lotion Sunscreen", 100, 549.00, 549.00, 185.00, 185, "2024-02-15", 6.2, "thin_vol"),
        ("SKU013", "VLR-SUN-MIST-80", "GlowMist Invisible Sunscreen Spray 80ml", "Sunscreens", "Spray Sunscreen", 80, 899.00, 899.00, 265.00, 150, "2025-04-01", 2.4, "core"),
        ("SKU014", "VLR-SUN-MINR-50", "LiteGuard Mineral Sunscreen SPF 50 50g", "Sunscreens", "Mineral Sunscreen", 50, 649.00, 649.00, 170.00, 118, "2024-04-15", 2.6, "core"),
        ("SKU015", "VLR-SUN-MINI-20", "PocketSun Mini Sunscreen SPF 50 20g", "Sunscreens", "Mini Sunscreen", 20, 299.00, 299.00, 98.00, 75, "2024-06-01", 5.5, "thin_vol"),
        ("SKU016", "VLR-SUN-STCK-18", "CoolStick Sunscreen SPF 50 18g", "Sunscreens", "Stick Sunscreen", 18, 599.00, 599.00, 162.00, 88, "2024-08-01", 2.1, "core"),
        # Moisturizers (7)
        ("SKU017", "VLR-MOI-CERM-50", "CloudLock Ceramide Moisturizer 50g", "Moisturizers", "Barrier Cream", 50, 749.00, 699.00, 150.00, 130, "2024-01-15", 6.8, "hero"),
        ("SKU018", "VLR-MOI-GEL-50", "HydroGel Oil-Free Moisturizer 50g", "Moisturizers", "Gel Moisturizer", 50, 599.00, 599.00, 132.00, 125, "2024-01-15", 5.0, "core"),
        ("SKU019", "VLR-MOI-OAT-50", "VelvetCalm Oat Night Cream 50g", "Moisturizers", "Night Cream", 50, 799.00, 799.00, 175.00, 140, "2024-03-01", 2.7, "core"),
        ("SKU020", "VLR-MOI-SQUL-100", "DewRich Squalane Barrier Cream 100g", "Moisturizers", "Rich Cream", 100, 999.00, 999.00, 228.00, 210, "2024-04-01", 2.8, "core"),
        ("SKU021", "VLR-MOI-LOTN-100", "AquaWhisk Light Lotion 100ml", "Moisturizers", "Light Lotion", 100, 499.00, 499.00, 128.00, 165, "2024-02-01", 2.3, "core"),
        ("SKU022", "VLR-MOI-ROSE-50", "RoseBloom Glow Cream 50g", "Moisturizers", "Glow Cream", 50, 549.00, 549.00, 162.00, 135, "2024-01-20", 0.7, "slow_mover"),
        ("SKU023", "VLR-MOI-MASK-50", "SilkWhip Sleeping Mask 50g", "Moisturizers", "Sleeping Mask", 50, 849.00, 849.00, 230.00, 148, "2025-05-01", 1.1, "slow_mover"),
        # Cleansers (8) — incl. heavy-weight value pack & ultra-low AOV mini
        ("SKU024", "VLR-CLN-FOAM-100", "GentleCloud Foaming Cleanser 100ml", "Cleansers", "Foaming Cleanser", 100, 399.00, 399.00, 95.00, 155, "2024-01-15", 5.8, "core"),
        ("SKU025", "VLR-CLN-SALI-100", "ClearZing 2% Salicylic Face Wash 100ml", "Cleansers", "Acne Cleanser", 100, 449.00, 449.00, 108.00, 160, "2024-01-15", 5.4, "core"),
        ("SKU026", "VLR-CLN-VALU-250", "MegaClean Gentle Cleanser Value 250ml", "Cleansers", "Value Cleanser", 250, 549.00, 549.00, 178.00, 360, "2024-03-01", 6.4, "thin_vol"),
        ("SKU027", "VLR-CLN-MINI-50", "TrialGlow Mini Cleanser 50ml", "Cleansers", "Mini Cleanser", 50, 249.00, 249.00, 86.00, 100, "2024-05-01", 5.8, "thin_vol"),
        ("SKU028", "VLR-CLN-BALM-60", "MeltAway Cleansing Balm 60g", "Cleansers", "Balm Cleanser", 60, 649.00, 649.00, 158.00, 140, "2024-04-01", 2.2, "core"),
        ("SKU029", "VLR-CLN-OATS-100", "OatSoothe Cream Cleanser 100ml", "Cleansers", "Cream Cleanser", 100, 429.00, 429.00, 106.00, 155, "2024-06-01", 2.0, "core"),
        ("SKU030", "VLR-CLN-VITC-100", "BrightWash Vitamin C Face Wash 100ml", "Cleansers", "Gel Cleanser", 100, 399.00, 399.00, 100.00, 155, "2024-07-01", 2.5, "core"),
        ("SKU031", "VLR-CLN-CHAR-100", "DetoxCharcoal Pore Cleanser 100ml", "Cleansers", "Clay Cleanser", 100, 379.00, 379.00, 102.00, 160, "2024-08-01", 1.7, "core"),
        # Toners (5) — incl. 2 slow movers
        ("SKU032", "VLR-TON-HYDR-150", "HydraMist Rose & Niacinamide Toner 150ml", "Toners", "Hydrating Toner", 150, 499.00, 499.00, 102.00, 210, "2024-01-15", 5.1, "hero"),
        ("SKU033", "VLR-TON-BHA-120", "PoreClear 2% BHA Exfoliating Toner 120ml", "Toners", "Exfoliating Toner", 120, 599.00, 599.00, 128.00, 180, "2024-03-01", 3.0, "core"),
        ("SKU034", "VLR-TON-RICE-150", "RiceGlow Milky Hydrating Toner 150ml", "Toners", "Milky Toner", 150, 549.00, 549.00, 118.00, 215, "2024-04-15", 2.4, "core"),
        ("SKU035", "VLR-TON-GRNT-150", "CalmLeaf Green Tea Toner 150ml", "Toners", "Soothing Toner", 150, 449.00, 449.00, 125.00, 210, "2024-02-01", 0.65, "slow_mover"),
        ("SKU036", "VLR-TON-WTCH-100", "HerbalBalance Witch Hazel Mist 100ml", "Toners", "Astringent Toner", 100, 349.00, 349.00, 108.00, 165, "2024-02-01", 0.55, "slow_mover"),
    ]

    products_rows = []
    sku_meta = {}
    for s in sku_specs:
        pid, code, name, cat, sub, pack, mrp_cur, mrp_pre, cost, wt, launch, bwt, role = s
        products_rows.append({
            "product_id": pid,
            "sku_code": code,
            "product_name": name,
            "category": cat,
            "sub_category": sub,
            "pack_size_ml_g": pack,
            "list_price": mrp_cur,
            "unit_cost": cost,
            "gst_rate": 0.1800,
            "rto_resalable_pct": 0.8500,
            "return_resalable_pct": 0.0000,
            "weight_grams": wt,
            "launch_date": launch,
            "is_active": 1,
            "is_synthetic": 1,
        })
        sku_meta[pid] = {
            "category": cat,
            "mrp_cur": mrp_cur,
            "mrp_pre": mrp_pre,
            "cost": cost,
            "weight_g": wt,
            "launch": date.fromisoformat(launch),
            "base_wt": bwt,
            "role": role,
        }
    products_df = pd.DataFrame(products_rows)

    # Marketing Campaigns (44 paid/visibility + 1 CMP_ORG = 45 rows)
    camp_specs = [
        ("CMP_ORG", "Organic & Direct Traffic", "Organic/Direct", "All", "Organic", "All India", "2024-01-01", None, 0, None, 0.0),
        # Meta (14)
        ("CMP001", "Meta Evergreen Prospecting — Serums", "Meta", "Website", "Prospecting", "Gen Z Tier-1", "2024-12-01", None, 0, None, 1.5),
        ("CMP002", "Meta Evergreen Retargeting — DPA", "Meta", "Website", "Retargeting", "Site Visitors", "2024-12-01", None, 1, "COMEBACK15", 1.2),
        ("CMP003", "Meta Broad India — Reels UGC", "Meta", "Website", "Prospecting", "Millennial Skincare", "2024-12-01", None, 0, None, 1.3),
        ("CMP004", "Meta Tier-2 Growth Push 2025", "Meta", "Website", "Prospecting", "Tier-2 Youth", "2025-04-01", "2025-11-30", 1, "VELORA20", 1.1),
        ("CMP005", "Meta Tier-2 Aggressive Scale 2026", "Meta", "Website", "Prospecting", "Tier-2 Broad", "2026-01-01", "2026-11-30", 1, "NEW25", 1.6),
        ("CMP006", "Meta Summer SPF Push 2025", "Meta", "Website", "Prospecting", "Broad India", "2025-03-01", "2025-06-30", 1, "SUN20", 0.9),
        ("CMP007", "Meta Summer SPF Push 2026", "Meta", "Website", "Prospecting", "Broad India", "2026-03-01", "2026-06-30", 1, "SUN25", 1.1),
        ("CMP008", "Meta Festive Glow Sale 2024", "Meta", "Website", "Festive Promo", "Broad India", "2024-12-15", "2024-12-31", 1, "EOY25", 0.8),
        ("CMP009", "Meta Diwali Dhamaka 2025", "Meta", "Website", "Festive Promo", "Broad India", "2025-10-01", "2025-11-15", 1, "DIWALI30", 1.8),
        ("CMP010", "Meta Diwali Mega Sale 2026", "Meta", "Website", "Festive Promo", "Broad India", "2026-10-01", "2026-11-15", 1, "DIWALI35", 2.0),
        ("CMP011", "Meta Independence Sale 2025", "Meta", "Website", "Festive Promo", "Broad India", "2025-08-05", "2025-08-20", 1, "AZADI25", 0.9),
        ("CMP012", "Meta Independence Sale 2026", "Meta", "Website", "Festive Promo", "Broad India", "2026-08-05", "2026-08-20", 1, "AZADI25", 1.0),
        ("CMP013", "Meta QComm Instant Awareness 2025", "Meta", "Quick-Commerce", "QComm Visibility", "Tier-1 Metro", "2025-05-01", "2025-11-30", 0, None, 0.7),
        ("CMP014", "Meta QComm Rapid Scale 2026", "Meta", "Quick-Commerce", "QComm Visibility", "Tier-1 Metro", "2025-12-01", "2026-11-30", 1, "FAST15", 1.2),
        # Google (11)
        ("CMP015", "Google Brand Search Evergreen", "Google", "Website", "Brand Search", "High Intent", "2024-12-01", None, 0, None, 1.4),
        ("CMP016", "Google Non-Brand Serums", "Google", "Website", "Non-Brand Search", "Skin Concern", "2024-12-01", None, 0, None, 1.2),
        ("CMP017", "Google Non-Brand Sunscreens", "Google", "Website", "Non-Brand Search", "SPF Seekers", "2024-12-01", None, 0, None, 0.9),
        ("CMP018", "Google Shopping PMax", "Google", "Website", "Prospecting", "Broad Intent", "2025-01-15", None, 0, None, 1.0),
        ("CMP019", "Google Mktpl Sponsored Search Y1", "Google", "Marketplace", "Non-Brand Search", "Marketplace Buyers", "2024-12-01", "2025-11-30", 0, None, 1.3),
        ("CMP020", "Google Mktpl Sponsored Search Y2", "Google", "Marketplace", "Non-Brand Search", "Marketplace Buyers", "2025-12-01", "2026-11-30", 0, None, 1.4),
        ("CMP021", "Google Festive Search 2025", "Google", "Website", "Festive Promo", "High Intent", "2025-10-01", "2025-11-15", 1, "GLOW20", 1.1),
        ("CMP022", "Google Festive Search 2026", "Google", "Website", "Festive Promo", "High Intent", "2026-10-01", "2026-11-15", 1, "GLOW20", 1.2),
        ("CMP023", "Google QComm Search Keywords Y1", "Google", "Quick-Commerce", "QComm Visibility", "Tier-1 Metro", "2024-12-01", "2025-11-30", 0, None, 0.5),
        ("CMP024", "Google QComm Search Keywords Y2", "Google", "Quick-Commerce", "QComm Visibility", "Tier-1 Metro", "2025-12-01", "2026-11-30", 0, None, 1.0),
        ("CMP025", "Google Barrier Launch Search", "Google", "Website", "Non-Brand Search", "Dry Skin", "2025-03-01", "2026-02-28", 0, None, 0.6),
        # Influencers (11)
        ("CMP026", "Influencers Micro Tier-1 Evergreen", "Influencers", "Website", "Creator Drop", "Gen Z Tier-1", "2024-12-01", None, 0, "GLOWCREW10", 1.2),
        ("CMP027", "Influencers Macro Derm Creators 2025", "Influencers", "Website", "Creator Drop", "Millennial Skincare", "2025-01-01", "2025-11-30", 1, "DERM15", 1.0),
        ("CMP028", "Influencers Macro Derm Creators 2026", "Influencers", "Website", "Creator Drop", "Millennial Skincare", "2025-12-01", "2026-11-30", 1, "DERM20", 1.1),
        ("CMP029", "Influencers Summer SPF Reels 2025", "Influencers", "Website", "Creator Drop", "Gen Z India", "2025-03-15", "2025-06-15", 1, "SPFSQUAD", 0.9),
        ("CMP030", "Influencers Summer SPF Reels 2026", "Influencers", "Website", "Creator Drop", "Gen Z India", "2026-03-15", "2026-06-15", 1, "SPFSQUAD", 1.0),
        ("CMP031", "Influencers Monsoon Routine 2025", "Influencers", "Website", "Creator Drop", "Oily Skin", "2025-07-01", "2025-09-15", 0, "MONSOON10", 0.7),
        ("CMP032", "Influencers Monsoon Routine 2026", "Influencers", "Website", "Creator Drop", "Oily Skin", "2026-07-01", "2026-09-15", 0, "MONSOON10", 0.8),
        ("CMP033", "Influencers Diwali Gifting 2025", "Influencers", "Website", "Festive Promo", "Broad India", "2025-10-05", "2025-11-10", 1, "FESTIVE25", 1.3),
        ("CMP034", "Influencers Diwali Gifting 2026", "Influencers", "Website", "Festive Promo", "Broad India", "2026-10-05", "2026-11-10", 1, "FESTIVE25", 1.4),
        ("CMP035", "Influencers QComm 10-Min Challenge", "Influencers", "Quick-Commerce", "QComm Visibility", "Gen Z Tier-1", "2025-09-01", "2026-11-30", 0, None, 0.9),
        ("CMP036", "Influencers Mktpl Pink Event", "Influencers", "Marketplace", "Festive Promo", "Marketplace Buyers", "2025-11-01", "2026-11-30", 1, "PINK20", 0.8),
        # Affiliates (8)
        ("CMP037", "Affiliates Coupon Aggregators Y1", "Affiliates", "Website", "Affiliate", "Deal Hunters", "2024-12-01", "2025-11-30", 1, "SAVE25", 1.2),
        ("CMP038", "Affiliates Coupon Aggregators Y2", "Affiliates", "Website", "Affiliate", "Deal Hunters", "2025-12-01", "2026-11-30", 1, "SAVE30", 1.6),
        ("CMP039", "Affiliates Cashback Partners", "Affiliates", "Website", "Affiliate", "Price Sensitive", "2024-12-01", None, 1, "CASH30", 1.0),
        ("CMP040", "Affiliates Editorial Beauty Lists", "Affiliates", "Marketplace", "Affiliate", "Research Buyers", "2024-12-01", None, 0, None, 0.7),
        ("CMP041", "Affiliates Student Discount Portal", "Affiliates", "Website", "Affiliate", "Gen Z Students", "2025-02-01", None, 1, "CAMPUS25", 0.8),
        ("CMP042", "Affiliates Festive Mega Code 2025", "Affiliates", "Website", "Festive Promo", "Deal Hunters", "2025-10-01", "2025-11-15", 1, "MEGA35", 1.5),
        ("CMP043", "Affiliates Festive Mega Code 2026", "Affiliates", "Website", "Festive Promo", "Deal Hunters", "2026-10-01", "2026-11-15", 1, "MEGA35", 1.7),
        ("CMP044", "Affiliates Mktpl Clearance Push", "Affiliates", "Marketplace", "Affiliate", "Deal Hunters", "2025-06-01", "2026-11-30", 1, "CLEAR30", 0.9),
        ("CMP045", "Meta Marketplace Retargeting Y1", "Meta", "Marketplace", "Retargeting", "Marketplace Buyers", "2024-12-01", "2025-11-30", 1, "MKT15", 2.0),
        ("CMP046", "Meta Marketplace Festive & Always-On Y2", "Meta", "Marketplace", "Prospecting", "Marketplace Buyers", "2025-12-01", "2026-11-30", 1, "MKT20", 2.2),
        ("CMP047", "Influencers Marketplace Storefront Push", "Influencers", "Marketplace", "Creator Drop", "Marketplace Buyers", "2024-12-01", None, 0, None, 1.3),
    ]

    camp_rows = []
    camp_weights = {}
    for c in camp_specs:
        cid, name, ch, s_target, obj, seg, sd, ed, disc_led, pcode, wt = c
        camp_rows.append({
            "campaign_id": cid,
            "campaign_name": name,
            "channel": ch,
            "sales_channel_target": s_target,
            "objective": obj,
            "target_segment": seg,
            "start_date": sd,
            "end_date": ed,
            "is_discount_led": disc_led,
            "promo_code": pcode,
            "is_synthetic": 1,
        })
        camp_weights[cid] = (ch, s_target, date.fromisoformat(sd), date.fromisoformat(ed) if ed else END_DATE, disc_led, pcode, wt)
    campaigns_df = pd.DataFrame(camp_rows)

    # 28 Indian Cities: (city, state, tier, zone, pin_prefix, wt_y1, wt_y2, cod_bias, rto_mult)
    # Hotspot Tier-2 North/East cities (P8): Lucknow, Jaipur, Patna, Kanpur, Guwahati
    city_specs = [
        # Tier-1 (8)
        ("Mumbai", "Maharashtra", "Tier-1", "Local", "400", 13.0, 11.2, 0.20, 0.85),
        ("Bengaluru", "Karnataka", "Tier-1", "Metro", "560", 12.0, 10.6, 0.18, 0.80),
        ("Delhi NCR", "Delhi", "Tier-1", "Metro", "110", 10.5, 9.5, 0.30, 1.05),
        ("Hyderabad", "Telangana", "Tier-1", "Metro", "500", 7.0, 6.4, 0.22, 0.85),
        ("Pune", "Maharashtra", "Tier-1", "Regional", "411", 6.0, 5.5, 0.22, 0.88),
        ("Chennai", "Tamil Nadu", "Tier-1", "Metro", "600", 5.0, 4.5, 0.24, 0.90),
        ("Kolkata", "West Bengal", "Tier-1", "Metro", "700", 4.2, 3.8, 0.32, 1.08),
        ("Ahmedabad", "Gujarat", "Tier-1", "Regional", "380", 3.8, 3.5, 0.30, 0.98),
        # Tier-2 (16) — incl. 5 high-revenue high-RTO hotspots
        ("Lucknow", "Uttar Pradesh", "Tier-2", "Rest of India", "226", 3.6, 4.9, 0.70, 1.90),
        ("Jaipur", "Rajasthan", "Tier-2", "Rest of India", "302", 3.5, 4.6, 0.66, 1.82),
        ("Patna", "Bihar", "Tier-2", "Rest of India", "800", 2.4, 3.5, 0.74, 2.00),
        ("Kanpur", "Uttar Pradesh", "Tier-2", "Rest of India", "208", 2.0, 2.9, 0.72, 1.95),
        ("Guwahati", "Assam", "Tier-2", "Northeast/JK", "781", 1.8, 2.6, 0.68, 1.95),
        ("Chandigarh", "Chandigarh", "Tier-2", "Regional", "160", 2.5, 2.4, 0.34, 0.96),
        ("Indore", "Madhya Pradesh", "Tier-2", "Regional", "452", 2.4, 2.3, 0.44, 1.12),
        ("Surat", "Gujarat", "Tier-2", "Regional", "395", 2.3, 2.2, 0.42, 1.08),
        ("Kochi", "Kerala", "Tier-2", "Rest of India", "682", 2.0, 1.9, 0.28, 0.90),
        ("Coimbatore", "Tamil Nadu", "Tier-2", "Rest of India", "641", 1.8, 1.7, 0.32, 0.95),
        ("Bhopal", "Madhya Pradesh", "Tier-2", "Rest of India", "462", 1.7, 1.7, 0.48, 1.18),
        ("Nagpur", "Maharashtra", "Tier-2", "Regional", "440", 1.7, 1.6, 0.44, 1.12),
        ("Vadodara", "Gujarat", "Tier-2", "Regional", "390", 1.5, 1.4, 0.40, 1.05),
        ("Visakhapatnam", "Andhra Pradesh", "Tier-2", "Rest of India", "530", 1.4, 1.4, 0.42, 1.08),
        ("Bhubaneswar", "Odisha", "Tier-2", "Rest of India", "751", 1.3, 1.3, 0.50, 1.22),
        ("Ludhiana", "Punjab", "Tier-2", "Rest of India", "141", 1.3, 1.3, 0.46, 1.15),
        # Tier-3 (4)
        ("Dehradun", "Uttarakhand", "Tier-3", "Rest of India", "248", 1.4, 1.6, 0.52, 1.20),
        ("Mysuru", "Karnataka", "Tier-3", "Regional", "570", 1.3, 1.4, 0.38, 1.00),
        ("Ranchi", "Jharkhand", "Tier-3", "Rest of India", "834", 1.3, 1.7, 0.62, 1.42),
        ("Raipur", "Chhattisgarh", "Tier-3", "Rest of India", "492", 1.3, 1.6, 0.58, 1.35),
    ]
    city_df = pd.DataFrame(
        city_specs,
        columns=["city", "state", "tier", "zone", "pin_prefix", "wt_y1", "wt_y2", "cod_bias", "rto_mult"],
    )

    avg_gm = ((products_df["list_price"] / 1.18 - products_df["unit_cost"]) / (products_df["list_price"] / 1.18)).mean()
    print(f"  Products: {len(products_df)} SKUs | Avg ex-GST Gross Margin: {avg_gm:.1%}")
    print(f"  Campaigns: {len(campaigns_df)} (incl. CMP_ORG) | Cities: {len(city_df)} "
          f"(T1={sum(city_df['tier']=='Tier-1')}, T2={sum(city_df['tier']=='Tier-2')}, T3={sum(city_df['tier']=='Tier-3')})")
    return products_df, sku_meta, campaigns_df, camp_weights, city_df


# =============================================================================
# STAGE B — Customers & Customer Acquisition (Dates, Channels, City Mix)
# =============================================================================
def day_demand_weight(d: date) -> float:
    """Macro growth (~32% YoY) + Indian festive/summer/payday/weekend seasonality."""
    idx = (d - START_DATE).days
    trend = 1.0 + 0.34 * (idx / DAYS_COUNT)  # +34% steady scale over 24m
    # Festive peaks
    m, day_num = d.month, d.day
    fest = 1.0
    if m == 10 and day_num >= 5:
        fest = 1.68  # Navratri / Diwali shopping
    elif m == 11 and day_num <= 16:
        fest = 1.75  # Diwali / Pink-style sale
    elif m == 12 and day_num >= 18:
        fest = 1.25  # Year-end sale
    elif m == 8 and 6 <= day_num <= 19:
        fest = 1.32  # Independence Day sale
    elif m in (3, 6) and 1 <= day_num <= 10:
        fest = 1.20  # Seasonal sales
    elif m in (4, 5):
        fest = 1.12  # Summer sunscreen surge
    payday = 1.14 if day_num <= 5 else 1.0
    weekend = 1.12 if d.weekday() >= 4 else 1.0
    return trend * fest * payday * weekend


def stage_b_customers(rng: np.random.Generator, city_df: pd.DataFrame, camp_weights: dict):
    print("\n=== STAGE B: Customers & Customer Acquisition ===")

    day_w = np.array([day_demand_weight(d) for d in ALL_DAYS], dtype=float)
    day_p = day_w / day_w.sum()
    acq_day_idx = np.sort(rng.choice(DAYS_COUNT, size=N_CUSTOMERS, p=day_p))
    acq_dates = [ALL_DAYS[i] for i in acq_day_idx]

    # Precompute active campaigns per day per (channel, sales_channel_target)
    active_by_day_ch = {}
    for i, d in enumerate(ALL_DAYS):
        for ch in ("Meta", "Google", "Influencers", "Affiliates"):
            cands = []
            wts = []
            for cid, (c_ch, s_tgt, sd, ed, _, _, wt) in camp_weights.items():
                if c_ch == ch and sd <= d <= ed:
                    cands.append((cid, s_tgt))
                    wts.append(wt)
            w_arr = np.array(wts, dtype=float)
            active_by_day_ch[(i, ch)] = (cands, w_arr / w_arr.sum())

    # Channel mix shifts toward Meta + Affiliates in Year 2 (P1)
    ch_names = np.array(["Meta", "Google", "Influencers", "Affiliates", "Organic/Direct"])
    p_y1 = np.array([0.38, 0.20, 0.16, 0.09, 0.17])
    p_y2 = np.array([0.44, 0.17, 0.15, 0.11, 0.13])

    c_w1 = city_df["wt_y1"].to_numpy(dtype=float, copy=True); c_w1 /= c_w1.sum()
    c_w2 = city_df["wt_y2"].to_numpy(dtype=float, copy=True); c_w2 /= c_w2.sum()
    city_names = city_df["city"].to_numpy()
    city_states = city_df["state"].to_numpy()
    city_tiers = city_df["tier"].to_numpy()
    city_pins = city_df["pin_prefix"].to_numpy()
    city_zones = city_df["zone"].to_numpy()
    city_cod = city_df["cod_bias"].to_numpy()
    city_rto_m = city_df["rto_mult"].to_numpy()

    age_opts = np.array(["18-24", "25-30", "31-35", "36+"])
    age_p = np.array([0.34, 0.40, 0.18, 0.08])
    gen_opts = np.array(["Female", "Male", "Non-Binary", "Prefer not to say"])
    gen_p = np.array([0.74, 0.21, 0.02, 0.03])

    utm_map = {
        "Meta": ["ig_paid_reels", "ig_stories", "fb_feed", "meta_dpa"],
        "Google": ["google_cpc_brand", "google_cpc_nb", "google_pmax", "mktpl_search"],
        "Influencers": ["creator_ig", "creator_yt", "derm_reel"],
        "Affiliates": ["coupon_site", "cashback_app", "editorial_ref"],
        "Organic/Direct": ["direct", "organic_search", "word_of_mouth"],
    }
    attr_map = {
        "Meta": "7d-Click 1d-View",
        "Google": "Last-Click 7d",
        "Influencers": "UTM/Promo Code",
        "Affiliates": "UTM/Promo Code",
        "Organic/Direct": "Organic",
    }

    cust_rows = []
    acq_rows = []
    cust_meta = []

    for i in range(N_CUSTOMERS):
        cid = f"CUST{i+1:06d}"
        d_idx = acq_day_idx[i]
        d = acq_dates[i]
        frac = d_idx / DAYS_COUNT  # 0..1 across 24m

        # Channel mix smoothly drifts from p_y1 to p_y2
        ch_p = (1.0 - frac) * p_y1 + frac * p_y2
        ch_p /= ch_p.sum()
        acq_ch = str(rng.choice(ch_names, p=ch_p))

        # City mix drifts toward Tier-2 hotspots in Year 2
        cw = (1.0 - frac) * c_w1 + frac * c_w2
        cw /= cw.sum()
        ci = int(rng.choice(len(city_names), p=cw))
        city = str(city_names[ci])
        state = str(city_states[ci])
        tier = str(city_tiers[ci])
        zone = str(city_zones[ci])
        pincode = f"{city_pins[ci]}{rng.integers(100, 999)}"

        # Campaign + acquisition sales channel
        if acq_ch == "Organic/Direct":
            camp_id = "CMP_ORG"
            # Organic/Direct sales channel shifts toward Q-Comm in Y2
            sc_p = np.array([0.54 - 0.10 * frac, 0.34 - 0.04 * frac, 0.12 + 0.14 * frac])
            sc_p /= sc_p.sum()
            acq_sc = str(rng.choice(["Website", "Marketplace", "Quick-Commerce"], p=sc_p))
        else:
            cands, c_probs = active_by_day_ch[(d_idx, acq_ch)]
            pick = int(rng.choice(len(cands), p=c_probs))
            camp_id, s_tgt = cands[pick]
            if s_tgt == "All":
                acq_sc = str(rng.choice(["Website", "Marketplace", "Quick-Commerce"], p=[0.55, 0.30, 0.15]))
            else:
                acq_sc = s_tgt

        # Signup date 0-7 days before acquisition
        signup_lag = int(rng.integers(0, 8)) if rng.random() < 0.30 else 0
        signup_d = max(START_DATE - timedelta(days=14), d - timedelta(days=signup_lag))

        # CRM opt-in reflects channel ownership!
        opt_p = 0.88 if acq_sc == "Website" else (0.22 if acq_sc == "Marketplace" else 0.12)
        opted_in = int(rng.random() < opt_p)

        cust_rows.append({
            "customer_id": cid,
            "signup_date": signup_d.isoformat(),
            "age_group": str(rng.choice(age_opts, p=age_p)),
            "gender": str(rng.choice(gen_opts, p=gen_p)),
            "city": city,
            "state": state,
            "city_tier": tier,
            "pincode": pincode,
            "is_email_opted_in": opted_in,
            "is_synthetic": 1,
        })
        acq_rows.append({
            "customer_id": cid,
            "first_order_id": None,  # back-filled in Stage C
            "acquisition_date": d.isoformat(),
            "acquisition_channel": acq_ch,
            "campaign_id": camp_id,
            "acquisition_sales_channel": acq_sc,
            "attributed_cac": 0.00,  # back-filled after Stage D spend reconciliation
            "attribution_model": attr_map[acq_ch],
            "utm_source": str(rng.choice(utm_map[acq_ch])),
            "is_synthetic": 1,
        })
        cust_meta.append({
            "customer_id": cid,
            "acq_date": d,
            "acq_idx": d_idx,
            "acq_ch": acq_ch,
            "camp_id": camp_id,
            "acq_sc": acq_sc,
            "city": city,
            "state": state,
            "tier": tier,
            "zone": zone,
            "cod_bias": float(city_cod[ci]),
            "rto_mult": float(city_rto_m[ci]),
        })

    customers_df = pd.DataFrame(cust_rows)
    acq_df = pd.DataFrame(acq_rows)
    y1 = acq_df[acq_df["acquisition_date"] < "2025-12-01"]
    y2 = acq_df[acq_df["acquisition_date"] >= "2025-12-01"]
    print(f"  Customers: {len(customers_df):,} (Y1={len(y1):,}, Y2={len(y2):,}, YoY={(len(y2)/len(y1)-1):.1%})")
    print("  Acq Channel Y1 %:", (y1["acquisition_channel"].value_counts(normalize=True) * 100).round(1).to_dict())
    print("  Acq Channel Y2 %:", (y2["acquisition_channel"].value_counts(normalize=True) * 100).round(1).to_dict())
    return customers_df, acq_df, cust_meta


# =============================================================================
# STAGE C + E CORE — Orders, Order Items, Deliveries, Returns, Payments
# (Tightly coupled chronologically so Order 1 return/RTO affects repeat rate!)
# =============================================================================
def pick_basket(rng: np.random.Generator, d: date, sku_ids: list[str], sku_meta: dict, n_items: int) -> list[str]:
    """Seasonal SKU probabilities + realistic co-purchase routine pairs (P7)."""
    eligible = []
    weights = []
    m = d.month
    stockout_sun = (date(2025, 5, 18) <= d <= date(2025, 5, 29)) or (date(2026, 5, 15) <= d <= date(2026, 5, 28))

    for pid in sku_ids:
        meta = sku_meta[pid]
        if meta["launch"] > d:
            continue
        w = meta["base_wt"]
        cat = meta["category"]
        if cat == "Sunscreens":
            w *= 1.90 if m in (3, 4, 5, 6) else (0.65 if m in (12, 1) else 1.0)
            if pid == "SKU010" and stockout_sun:
                w *= 0.12  # summer stockout suppression (P14)!
        elif cat == "Moisturizers":
            w *= 1.50 if m in (11, 12, 1, 2) else (0.85 if m in (4, 5, 6) else 1.0)
        elif cat in ("Cleansers", "Toners"):
            w *= 1.22 if m in (7, 8, 9) else 1.0
        eligible.append(pid)
        weights.append(w)

    w_arr = np.array(weights, dtype=float)
    p_arr = w_arr / w_arr.sum()

    pairs = {
        "SKU001": "SKU010",  # Vit C Serum + Gel Sunscreen
        "SKU010": "SKU001",
        "SKU002": "SKU017",  # Niacinamide Serum + Ceramide Moisturizer
        "SKU017": "SKU002",
        "SKU024": "SKU032",  # Gentle Cleanser + Hydrating Toner
        "SKU032": "SKU024",
        "SKU025": "SKU018",  # Salicylic Wash + Oil-Free Moisturizer
        "SKU018": "SKU025",
    }

    chosen = []
    first = str(rng.choice(eligible, p=p_arr))
    chosen.append(first)
    if n_items >= 2 and first in pairs and pairs[first] in eligible and rng.random() < 0.36:
        chosen.append(pairs[first])
    while len(chosen) < n_items:
        cand = str(rng.choice(eligible, p=p_arr))
        if cand not in chosen:
            chosen.append(cand)
    return chosen


def shipping_cost_calc(zone: str, sales_ch: str, total_wt_g: int, total_qty: int) -> tuple[float, str]:
    if sales_ch == "Quick-Commerce":
        return round(min(22.0 * total_qty, 85.0), 2), "Dark Store"
    if sales_ch == "Marketplace":
        extra = max(0, (total_wt_g - 500 + 499) // 500) * 14.0
        return round(52.0 + extra, 2), "Platform Fulfilled"
    # Website 3PL zone slab
    base_map = {
        "Local": 44.0,
        "Regional": 54.0,
        "Metro": 62.0,
        "Rest of India": 84.0,
        "Northeast/JK": 106.0,
    }
    base = base_map.get(zone, 72.0)
    extra = max(0, (total_wt_g - 500 + 499) // 500) * 22.0
    return round(base + extra, 2), ""


def compute_discount_pct(
    rng: np.random.Generator,
    d: date,
    sales_ch: str,
    acq_ch: str,
    is_disc_led: int,
    is_first: bool,
    cust_disc_affinity: float,
) -> tuple[float, str]:
    """Return (order_discount_pct, discount_type). Year 2 drifts upward ~4–5 pp (P1)."""
    frac = (d - START_DATE).days / DAYS_COUNT
    m, day_num = d.month, d.day
    is_fest = (m == 10 and day_num >= 5) or (m == 11 and day_num <= 16)
    is_sale = (m == 8 and 6 <= day_num <= 19) or (m in (3, 6) and 1 <= day_num <= 10) or (m == 12 and day_num >= 18)

    # Probability order receives a discount rises sharply in Year 2 (P1)
    base_p = 0.44 + 0.30 * frac + (0.24 if is_fest else 0.0) + (0.14 if is_sale else 0.0)
    base_p += 0.22 if acq_ch == "Affiliates" else (0.10 if is_disc_led else 0.0)
    base_p += 0.08 * cust_disc_affinity
    if rng.random() > min(0.95, max(0.16, base_p)):
        return 0.0, "None"

    if is_fest:
        pct = float(rng.uniform(0.17, 0.30) + 0.10 * frac)
        dtype = "Festive Sale"
    elif acq_ch == "Affiliates":
        pct = float(rng.uniform(0.22, 0.38))
        dtype = "Coupon"
    elif is_sale:
        pct = float(rng.uniform(0.12, 0.22) + 0.09 * frac)
        dtype = "Flash Sale"
    elif is_first and is_disc_led:
        pct = float(rng.uniform(0.12, 0.24) + 0.08 * frac)
        dtype = "First-Order"
    else:
        roll = rng.random()
        if roll < 0.45:
            pct = float(rng.uniform(0.06, 0.13) + 0.05 * frac)
            dtype = "Bundle"
        elif roll < 0.80:
            pct = float(rng.uniform(0.10, 0.20) + 0.09 * frac)
            dtype = "Coupon"
        else:
            pct = float(rng.uniform(0.22, 0.35) + 0.05 * frac)
            dtype = "Clearance"
    return round(min(0.42, max(0.05, pct)), 4), dtype


def stage_c_e_transactions(
    rng: np.random.Generator,
    cust_meta: list[dict],
    sku_meta: dict,
    camp_weights: dict,
):
    print("\n=== STAGE C & E: Orders, Order Items, Deliveries, Returns, Payments ===")
    sku_ids = list(sku_meta.keys())
    website_couriers = np.array(["Delhivery", "BlueDart", "Xpressbees", "Ecom Express"])
    courier_p = np.array([0.36, 0.22, 0.24, 0.18])
    rto_reasons = np.array([
        "Customer Refused COD",
        "Fake/Incomplete Address",
        "Customer Unavailable",
        "Unreachable Phone",
        "Duplicate Order",
    ])
    rto_reason_p_cod = np.array([0.44, 0.20, 0.18, 0.13, 0.05])
    rto_reason_p_pre = np.array([0.08, 0.30, 0.34, 0.24, 0.04])
    ret_reasons = np.array([
        "Allergic Reaction / Skin Issue",
        "Damaged / Leaked Bottle",
        "Wrong Product Sent",
        "Pump / Packaging Defect",
        "Did Not Like Texture/Fragrance",
        "Expired / Near Expiry",
        "Changed Mind",
    ])
    ret_reason_p = np.array([0.24, 0.16, 0.08, 0.10, 0.22, 0.04, 0.16])
    hr_p = np.array([
        0.015, 0.010, 0.006, 0.004, 0.004, 0.008, 0.016, 0.025, 0.036, 0.048, 0.055, 0.058,
        0.062, 0.055, 0.048, 0.045, 0.048, 0.055, 0.065, 0.075, 0.085, 0.078, 0.056, 0.038,
    ], dtype=float)
    hr_p /= hr_p.sum()

    # Pre-build active campaigns lookup by month for repeat-order last-touch attribution
    active_repeat_camps = {}
    for m_d in MONTHS:
        cands = []
        wts = []
        for cid, (ch, s_tgt, sd, ed, _, _, wt) in camp_weights.items():
            if cid != "CMP_ORG" and sd <= date(m_d.year, m_d.month, 15) <= ed:
                cands.append((cid, ch, s_tgt))
                wts.append(wt)
        w_arr = np.array(wts, dtype=float)
        active_repeat_camps[m_d] = (cands, w_arr / w_arr.sum())

    ch_repeat_base = {
        "Organic/Direct": 0.68,
        "Google": 0.62,
        "Influencers": 0.46,
        "Meta": 0.35,
        "Affiliates": 0.22,
    }

    orders_rows = []
    oi_rows = []
    del_rows = []
    ret_rows = []
    pay_rows = []
    first_order_ids = {}

    oid_seq = 0
    oi_seq = 0
    del_seq = 0
    ret_seq = 0
    pay_seq = 0

    for cm in cust_meta:
        cid = cm["customer_id"]
        acq_ch = cm["acq_ch"]
        city, state, tier, zone = cm["city"], cm["state"], cm["tier"], cm["zone"]
        cod_bias, rto_mult = cm["cod_bias"], cm["rto_mult"]
        cur_date = cm["acq_date"]

        # Latent customer traits (add realistic noise for ML!)
        cust_loyalty = float(np.clip(rng.lognormal(0.0, 0.36), 0.35, 2.3))
        cust_disc_aff = float(rng.normal(0.6 if acq_ch == "Affiliates" else 0.0, 0.5))

        order_num = 0
        max_orders = 9
        while order_num < max_orders and cur_date <= END_DATE:
            order_num += 1
            is_first = order_num == 1

            # Sales channel: Order 1 uses acq_sc; repeats mostly stick or migrate slightly to Q-Comm
            if is_first:
                sc = cm["acq_sc"]
                camp_id = cm["camp_id"]
                is_disc_led = camp_weights[camp_id][4]
                pcode = camp_weights[camp_id][5]
            else:
                if rng.random() < 0.72:
                    sc = cm["acq_sc"]
                else:
                    sc_y = (cur_date - START_DATE).days / DAYS_COUNT
                    sc_p = np.array([0.48 - 0.06 * sc_y, 0.30 - 0.04 * sc_y, 0.22 + 0.10 * sc_y])
                    sc_p /= sc_p.sum()
                    sc = str(rng.choice(["Website", "Marketplace", "Quick-Commerce"], p=sc_p))
                # Repeat attribution (45% direct/organic, 55% touched by retargeting/search/email)
                if rng.random() < 0.45:
                    camp_id = None
                    is_disc_led = 0
                    pcode = None
                else:
                    cands, c_probs = active_repeat_camps[month_start(cur_date)]
                    pick_c = int(rng.choice(len(cands), p=c_probs))
                    camp_id = cands[pick_c][0]
                    is_disc_led = camp_weights[camp_id][4]
                    pcode = camp_weights[camp_id][5]

            # Payment method
            if sc == "Quick-Commerce":
                cod_p = 0.09
            elif sc == "Marketplace":
                cod_p = np.clip(cod_bias * 0.78, 0.12, 0.50)
            else:
                cod_p = np.clip(cod_bias * 1.12, 0.18, 0.70)

            if rng.random() < cod_p:
                pay_method = "COD"
            else:
                pay_method = str(rng.choice(["UPI", "Card", "Wallet", "NetBanking"], p=[0.65, 0.22, 0.08, 0.05]))

            # Rare non-placed attempt (Cancelled ~2.4%, Payment Failed ~1.9%) — never on first order so cohort anchor stays clean!
            if not is_first and rng.random() < 0.043:
                non_status = "Cancelled" if rng.random() < 0.56 else "Payment Failed"
            else:
                non_status = None

            # Order timestamp
            hr = int(rng.choice(24, p=hr_p))
            otime = datetime(cur_date.year, cur_date.month, cur_date.day, hr, int(rng.integers(0, 60)), int(rng.integers(0, 60)))

            # Basket
            n_lines = int(rng.choice([1, 2, 3, 4], p=[0.42, 0.36, 0.16, 0.06]))
            basket = pick_basket(rng, cur_date, sku_ids, sku_meta, n_lines)
            disc_pct, disc_type = compute_discount_pct(rng, cur_date, sc, acq_ch, is_disc_led, is_first, cust_disc_aff)
            if disc_pct == 0.0:
                use_pcode = None
            else:
                use_pcode = pcode if pcode else f"{disc_type.upper().replace(' ', '').replace('-', '')}{int(round(disc_pct*100))}"

            oid_seq += 1
            oid = f"ORD{oid_seq:07d}"
            if is_first:
                first_order_ids[cid] = oid

            ord_gmv = 0.0
            ord_disc = 0.0
            ord_gross = 0.0
            ord_gst = 0.0
            total_wt = 0
            total_qty = 0
            has_serum = False
            ord_items_local = []

            for pid in basket:
                meta = sku_meta[pid]
                if meta["category"] == "Serums":
                    has_serum = True
                qty = int(rng.choice([1, 2, 3], p=[0.86, 0.12, 0.02]))
                mrp = meta["mrp_cur"] if cur_date >= PRICE_HIKE_DATE else meta["mrp_pre"]
                cost = meta["cost"]
                gst_r = 0.1800

                # High-vol thin-margin SKUs (P3) get heavier promos!
                line_dpct = disc_pct
                if meta["role"] == "thin_vol":
                    line_dpct = min(0.45, round(max(disc_pct, 0.18) + float(rng.uniform(0.05, 0.12)), 4))

                line_gmv = round(qty * mrp, 2)
                line_disc = round(line_gmv * line_dpct, 2)
                line_gross = round(line_gmv - line_disc, 2)
                line_net = round(line_gross / (1.0 + gst_r), 2)
                line_gst = round(line_gross - line_net, 2)

                oi_seq += 1
                oi_id = f"OI{oi_seq:08d}"
                oi_rows.append({
                    "order_item_id": oi_id,
                    "order_id": oid,
                    "product_id": pid,
                    "quantity": qty,
                    "unit_list_price": mrp,
                    "unit_cost": cost,
                    "gst_rate": gst_r,
                    "discount_amount": line_disc,
                    "discount_pct": round(line_disc / line_gmv, 4) if line_gmv > 0 else 0.0,
                    "gross_line_amount": line_gross,
                    "gst_amount": line_gst,
                    "net_line_amount": line_net,
                    "is_synthetic": 1,
                })
                ord_items_local.append((oi_id, pid, qty, line_gross, meta["role"]))
                ord_gmv += line_gmv
                ord_disc += line_disc
                ord_gross += line_gross
                ord_gst += line_gst
                total_wt += meta["weight_g"] * qty
                total_qty += qty

            ord_gmv = round(ord_gmv, 2)
            ord_disc = round(ord_disc, 2)
            ord_gross = round(ord_gross, 2)
            ord_gst = round(ord_gst, 2)

            if sc == "Website":
                ch_fee = 0.00
                pkg_cost = 30.00 if n_lines >= 3 else 25.00
            elif sc == "Marketplace":
                ch_fee = round(ord_gross * 0.22, 2)
                pkg_cost = 15.00
            else:
                ch_fee = round(ord_gross * 0.28, 2)
                pkg_cost = 10.00

            if non_status is not None:
                pkg_cost = 0.00
                orders_rows.append({
                    "order_id": oid,
                    "customer_id": cid,
                    "order_timestamp": otime.strftime("%Y-%m-%d %H:%M:%S"),
                    "order_date": cur_date.isoformat(),
                    "sales_channel": sc,
                    "campaign_id": camp_id,
                    "payment_method": pay_method,
                    "order_status": non_status,
                    "discount_code": use_pcode,
                    "discount_type": disc_type,
                    "gmv": ord_gmv,
                    "discount_amount": ord_disc,
                    "gross_revenue": ord_gross,
                    "gst_amount": ord_gst,
                    "channel_fee": 0.00 if non_status in ("Cancelled", "Payment Failed") else ch_fee,
                    "packaging_cost": pkg_cost,
                    "shipping_city": city,
                    "shipping_state": state,
                    "shipping_city_tier": tier,
                    "is_synthetic": 1,
                })
                pay_seq += 1
                pay_rows.append({
                    "transaction_id": f"PAY{pay_seq:08d}",
                    "order_id": oid,
                    "transaction_date": otime.strftime("%Y-%m-%d %H:%M:%S"),
                    "transaction_type": "Failed Attempt" if non_status == "Payment Failed" else ("Charge" if pay_method != "COD" else "COD Collection"),
                    "payment_method": pay_method,
                    "payment_gateway": "Razorpay" if (sc == "Website" and pay_method != "COD") else ("COD-3PL" if sc == "Website" else ("Marketplace Settlement" if sc == "Marketplace" else "QComm B2B")),
                    "amount": ord_gross,
                    "gateway_fee": 0.00,
                    "transaction_status": "Failed" if non_status == "Payment Failed" else "Pending",
                    "settlement_date": None,
                    "is_synthetic": 1,
                })
                gap = int(rng.integers(3, 21))
                cur_date = cur_date + timedelta(days=gap)
                continue

            # Dispatch & Delivery
            parcel_wt = total_wt + (70 if sc != "Quick-Commerce" else 20)
            fwd_ship, fixed_courier = shipping_cost_calc(zone, sc, parcel_wt, total_qty)
            courier = fixed_courier if fixed_courier else str(rng.choice(website_couriers, p=courier_p))
            disp_lag = 0 if sc == "Quick-Commerce" else int(rng.choice([0, 1, 2], p=[0.25, 0.55, 0.20]))
            disp_date = cur_date + timedelta(days=disp_lag)
            if sc == "Quick-Commerce":
                sla_days = 0
            elif zone in ("Local", "Regional"):
                sla_days = 3
            elif zone == "Metro":
                sla_days = 4
            elif zone == "Rest of India":
                sla_days = 6
            else:
                sla_days = 8
            promised_d = disp_date + timedelta(days=sla_days)

            # RTO Probability (P8: COD + Hotspot Tier-2 cities!)
            if sc == "Quick-Commerce":
                rto_p = 0.005
            elif pay_method != "COD":
                rto_p = 0.020 if tier == "Tier-1" else 0.032
            elif sc == "Marketplace":
                rto_p = np.clip(0.08 * rto_mult, 0.05, 0.19)
            else:
                base_rto = 0.11 if tier == "Tier-1" else (0.19 if tier == "Tier-2" else 0.23)
                rto_p = np.clip(base_rto * rto_mult, 0.08, 0.36)

            is_rto = rng.random() < rto_p
            order_status = "Completed"
            rev_ship = 0.00
            actual_del_d = None
            is_late = None
            rto_reason = None
            had_return = False

            if is_rto:
                del_status = "RTO"
                order_status = "RTO"
                rto_reason = str(rng.choice(rto_reasons, p=rto_reason_p_cod if pay_method == "COD" else rto_reason_p_pre))
                rev_ship = round(fwd_ship * 0.85, 2) if sc != "Quick-Commerce" else 0.00
            else:
                del_status = "Delivered"
                is_peak = disp_date.month in (7, 8, 10, 11)
                late_p = 0.22 if (is_peak and sc != "Quick-Commerce") else (0.06 if sc != "Quick-Commerce" else 0.01)
                if rng.random() < late_p:
                    is_late = 1
                    actual_del_d = promised_d + timedelta(days=int(rng.integers(1, 5)))
                else:
                    is_late = 0
                    early = int(rng.integers(0, min(2, sla_days) + 1))
                    actual_del_d = max(disp_date, promised_d - timedelta(days=early))

                # Post-delivery line returns (P9 discount lift + P13 night-glow retinol pump defect wave!)
                eff_disc = ord_disc / ord_gmv if ord_gmv > 0 else 0.0
                disc_ret_mult = 1.25 if eff_disc >= 0.25 else 1.0
                for oi_id, pid, qty, line_gross, role in ord_items_local:
                    if sc == "Quick-Commerce":
                        rp = 0.010
                    else:
                        cat = sku_meta[pid]["category"]
                        cat_r = {"Serums": 0.048, "Moisturizers": 0.036, "Sunscreens": 0.030, "Cleansers": 0.026, "Toners": 0.034}[cat]
                        rp = cat_r * disc_ret_mult
                        if role == "defect" and date(2025, 5, 1) <= cur_date <= date(2025, 8, 31):
                            rp = 0.165  # P13 pump defect spike!
                    if rng.random() < rp:
                        had_return = True
                        ret_req = actual_del_d + timedelta(days=int(rng.integers(1, 10)))
                        if ret_req > END_DATE:
                            ret_req = END_DATE
                        if role == "defect" and date(2025, 5, 1) <= cur_date <= date(2025, 8, 31):
                            reason = "Pump / Packaging Defect" if rng.random() < 0.78 else str(rng.choice(ret_reasons, p=ret_reason_p))
                        else:
                            reason = str(rng.choice(ret_reasons, p=ret_reason_p))
                        r_qty = 1 if qty == 1 else int(rng.integers(1, qty + 1))
                        refund_amt = round(line_gross * (r_qty / qty), 2)
                        ref_d = min(END_DATE, ret_req + timedelta(days=int(rng.integers(2, 7))))
                        is_resal = 1 if (reason == "Wrong Product Sent" and rng.random() < 0.4) else 0
                        ret_seq += 1
                        ret_rows.append({
                            "return_id": f"RET{ret_seq:07d}",
                            "order_id": oid,
                            "order_item_id": oi_id,
                            "product_id": pid,
                            "return_request_date": ret_req.isoformat(),
                            "refund_date": ref_d.isoformat(),
                            "returned_quantity": r_qty,
                            "return_reason": reason,
                            "refund_amount": refund_amt,
                            "is_resalable": is_resal,
                            "return_status": "Refunded",
                            "is_synthetic": 1,
                        })
                        # Refund payment event
                        pay_seq += 1
                        pay_rows.append({
                            "transaction_id": f"PAY{pay_seq:08d}",
                            "order_id": oid,
                            "transaction_date": datetime(ref_d.year, ref_d.month, ref_d.day, 14, 0, 0).strftime("%Y-%m-%d %H:%M:%S"),
                            "transaction_type": "Refund",
                            "payment_method": pay_method,
                            "payment_gateway": "Razorpay" if (sc == "Website" and pay_method != "COD") else ("COD-3PL" if sc == "Website" else ("Marketplace Settlement" if sc == "Marketplace" else "QComm B2B")),
                            "amount": refund_amt,
                            "gateway_fee": 0.00,
                            "transaction_status": "Success",
                            "settlement_date": min(END_DATE, ref_d + timedelta(days=3)).isoformat(),
                            "is_synthetic": 1,
                        })

                if had_return:
                    order_status = "Returned"
                    rev_ship = round((fwd_ship * 0.90) if sc != "Quick-Commerce" else 0.0, 2)
                elif sc != "Quick-Commerce" and rng.random() < 0.0016:
                    # Rare goodwill partial refund without physical return!
                    oi_id, pid, qty, line_gross, _ = ord_items_local[0]
                    gw_amt = round(min(line_gross * 0.25, 180.0), 2)
                    gw_d = min(END_DATE, actual_del_d + timedelta(days=int(rng.integers(1, 7))))
                    ret_seq += 1
                    ret_rows.append({
                        "return_id": f"RET{ret_seq:07d}",
                        "order_id": oid,
                        "order_item_id": None,
                        "product_id": pid,
                        "return_request_date": gw_d.isoformat(),
                        "refund_date": gw_d.isoformat(),
                        "returned_quantity": 1,
                        "return_reason": "Goodwill Partial Refund",
                        "refund_amount": gw_amt,
                        "is_resalable": 0,
                        "return_status": "Goodwill Refund No Return",
                        "is_synthetic": 1,
                    })
                    pay_seq += 1
                    pay_rows.append({
                        "transaction_id": f"PAY{pay_seq:08d}",
                        "order_id": oid,
                        "transaction_date": datetime(gw_d.year, gw_d.month, gw_d.day, 16, 0, 0).strftime("%Y-%m-%d %H:%M:%S"),
                        "transaction_type": "Refund",
                        "payment_method": pay_method,
                        "payment_gateway": "Razorpay" if (sc == "Website" and pay_method != "COD") else "Marketplace Settlement",
                        "amount": gw_amt,
                        "gateway_fee": 0.00,
                        "transaction_status": "Success",
                        "settlement_date": min(END_DATE, gw_d + timedelta(days=2)).isoformat(),
                        "is_synthetic": 1,
                    })

            # Write Delivery row
            del_seq += 1
            del_rows.append({
                "delivery_id": f"DEL{del_seq:07d}",
                "order_id": oid,
                "courier_partner": courier,
                "shipping_zone": zone,
                "dispatch_date": disp_date.isoformat(),
                "promised_delivery_date": promised_d.isoformat(),
                "actual_delivery_date": actual_del_d.isoformat() if actual_del_d else None,
                "delivery_status": del_status,
                "rto_reason": rto_reason,
                "shipping_cost": fwd_ship,
                "reverse_shipping_cost": rev_ship,
                "weight_grams": parcel_wt,
                "is_late": is_late,
                "is_synthetic": 1,
            })

            # Write Primary Payment row(s)
            pg = (
                "QComm B2B" if sc == "Quick-Commerce"
                else ("Marketplace Settlement" if sc == "Marketplace"
                      else ("COD-3PL" if pay_method == "COD" else ("Razorpay" if rng.random() < 0.72 else "Cashfree")))
            )
            settle_lag = 30 if sc == "Quick-Commerce" else (14 if sc == "Marketplace" else (7 if pay_method == "COD" else 2))

            if pay_method != "COD":
                # ~4% prepaid retry realism
                if rng.random() < 0.04:
                    pay_seq += 1
                    pay_rows.append({
                        "transaction_id": f"PAY{pay_seq:08d}",
                        "order_id": oid,
                        "transaction_date": (otime - timedelta(minutes=int(rng.integers(2, 15)))).strftime("%Y-%m-%d %H:%M:%S"),
                        "transaction_type": "Failed Attempt",
                        "payment_method": pay_method,
                        "payment_gateway": pg,
                        "amount": ord_gross,
                        "gateway_fee": 0.00,
                        "transaction_status": "Failed",
                        "settlement_date": None,
                        "is_synthetic": 1,
                    })
                pg_fee = round(ord_gross * 0.020, 2) if sc == "Website" else 0.00
                pay_seq += 1
                pay_rows.append({
                    "transaction_id": f"PAY{pay_seq:08d}",
                    "order_id": oid,
                    "transaction_date": otime.strftime("%Y-%m-%d %H:%M:%S"),
                    "transaction_type": "Charge",
                    "payment_method": pay_method,
                    "payment_gateway": pg,
                    "amount": ord_gross,
                    "gateway_fee": pg_fee,
                    "transaction_status": "Success",
                    "settlement_date": min(END_DATE, cur_date + timedelta(days=settle_lag)).isoformat(),
                    "is_synthetic": 1,
                })
                if is_rto:
                    rto_ref_d = min(END_DATE, disp_date + timedelta(days=int(rng.integers(8, 16))))
                    pay_seq += 1
                    pay_rows.append({
                        "transaction_id": f"PAY{pay_seq:08d}",
                        "order_id": oid,
                        "transaction_date": datetime(rto_ref_d.year, rto_ref_d.month, rto_ref_d.day, 11, 0, 0).strftime("%Y-%m-%d %H:%M:%S"),
                        "transaction_type": "Refund",
                        "payment_method": pay_method,
                        "payment_gateway": pg,
                        "amount": ord_gross,
                        "gateway_fee": 0.00,
                        "transaction_status": "Success",
                        "settlement_date": min(END_DATE, rto_ref_d + timedelta(days=3)).isoformat(),
                        "is_synthetic": 1,
                    })
            else:
                if is_rto:
                    pay_seq += 1
                    pay_rows.append({
                        "transaction_id": f"PAY{pay_seq:08d}",
                        "order_id": oid,
                        "transaction_date": datetime(disp_date.year, disp_date.month, disp_date.day, 18, 0, 0).strftime("%Y-%m-%d %H:%M:%S"),
                        "transaction_type": "COD Collection",
                        "payment_method": "COD",
                        "payment_gateway": pg,
                        "amount": ord_gross,
                        "gateway_fee": 0.00,
                        "transaction_status": "Failed",
                        "settlement_date": None,
                        "is_synthetic": 1,
                    })
                else:
                    cod_fee = 32.00 if sc == "Website" else 0.00
                    pay_seq += 1
                    pay_rows.append({
                        "transaction_id": f"PAY{pay_seq:08d}",
                        "order_id": oid,
                        "transaction_date": datetime(actual_del_d.year, actual_del_d.month, actual_del_d.day, 15, 30, 0).strftime("%Y-%m-%d %H:%M:%S"),
                        "transaction_type": "COD Collection",
                        "payment_method": "COD",
                        "payment_gateway": pg,
                        "amount": ord_gross,
                        "gateway_fee": cod_fee,
                        "transaction_status": "Success",
                        "settlement_date": min(END_DATE, actual_del_d + timedelta(days=settle_lag)).isoformat(),
                        "is_synthetic": 1,
                    })

            # Write Order Header
            orders_rows.append({
                "order_id": oid,
                "customer_id": cid,
                "order_timestamp": otime.strftime("%Y-%m-%d %H:%M:%S"),
                "order_date": cur_date.isoformat(),
                "sales_channel": sc,
                "campaign_id": camp_id,
                "payment_method": pay_method,
                "order_status": order_status,
                "discount_code": use_pcode,
                "discount_type": disc_type,
                "gmv": ord_gmv,
                "discount_amount": ord_disc,
                "gross_revenue": ord_gross,
                "gst_amount": ord_gst,
                "channel_fee": ch_fee,
                "packaging_cost": pkg_cost,
                "shipping_city": city,
                "shipping_state": state,
                "shipping_city_tier": tier,
                "is_synthetic": 1,
            })

            # Decide whether customer repeats (driven by channel P4, discount P9, serum/prepaid/outcome P12)
            base_p = ch_repeat_base[acq_ch]
            if not is_first:
                base_p = min(0.78, base_p * 1.18)  # habituated buyers repeat more
            eff_d = ord_disc / ord_gmv if ord_gmv > 0 else 0.0
            if eff_d == 0.0:
                base_p *= 1.24
            elif eff_d <= 0.15:
                base_p *= 1.06
            elif eff_d < 0.25:
                base_p *= 0.84
            else:
                base_p *= 0.56  # P9 discount-led buyers repeat much less!

            if tier == "Tier-1":
                base_p *= 1.10
            elif tier == "Tier-3":
                base_p *= 0.84
            if has_serum:
                base_p *= 1.24
            if pay_method != "COD":
                base_p *= 1.12
            else:
                base_p *= 0.86
            if is_rto or had_return:
                base_p *= 0.32
            if sc == "Quick-Commerce":
                base_p *= 1.08

            p_next = float(np.clip(base_p * cust_loyalty, 0.04, 0.86))
            if rng.random() >= p_next:
                break

            # Replenishment interval (log-normal ~50d Website/Mkt, ~30d Q-Comm)
            mu = np.log(32.0 if sc == "Quick-Commerce" else 52.0)
            gap = int(np.clip(rng.lognormal(mu, 0.42), 10, 195))
            cur_date = cur_date + timedelta(days=gap)

    orders_df = pd.DataFrame(orders_rows)
    oi_df = pd.DataFrame(oi_rows)
    del_df = pd.DataFrame(del_rows)
    ret_df = pd.DataFrame(ret_rows)
    pay_df = pd.DataFrame(pay_rows)

    placed = orders_df[orders_df["order_status"].isin(["Completed", "Returned", "RTO"])]
    print(f"  Orders: {len(orders_df):,} (Placed={len(placed):,}, Non-placed={len(orders_df)-len(placed):,})")
    print(f"  Order Items: {len(oi_df):,} | Deliveries: {len(del_df):,} | Returns: {len(ret_df):,} | Payments: {len(pay_df):,}")
    print(f"  Orders by channel: {placed['sales_channel'].value_counts().to_dict()}")
    print(f"  Status mix: {orders_df['order_status'].value_counts().to_dict()}")
    print(f"  Avg placed AOV (Gross): ₹{placed['gross_revenue'].mean():,.2f} | Orders/cust: {len(placed)/N_CUSTOMERS:.2f}")
    return orders_df, oi_df, del_df, ret_df, pay_df, first_order_ids


# =============================================================================
# STAGE D — Marketing Spend (Consistent with Acquisitions & CAC Drift)
# =============================================================================
def stage_d_marketing_spend(
    rng: np.random.Generator,
    acq_df: pd.DataFrame,
    orders_df: pd.DataFrame,
    camp_weights: dict,
):
    print("\n=== STAGE D: Marketing Spend (Daily Campaign-Level) ===")
    # Target monthly Paid CAC drift curve (Dec 2024 -> Nov 2026)
    cac_curves = {
        "Meta": (395.0, 715.0),         # +81% auction saturation drift!
        "Google": (320.0, 368.0),       # +15%
        "Influencers": (385.0, 540.0),  # +40%
        "Affiliates": (280.0, 365.0),   # +30%
    }
    cpm_curves = {
        "Meta": (145.0, 215.0),
        "Google": (240.0, 275.0),
        "Influencers": (180.0, 230.0),
        "Affiliates": (120.0, 145.0),
    }
    ctr_base = {"Meta": 0.014, "Google": 0.044, "Influencers": 0.018, "Affiliates": 0.031}
    over_attr = {"Meta": 1.34, "Google": 1.05, "Influencers": 1.16, "Affiliates": 1.14}

    acq_tmp = acq_df.copy()
    acq_tmp["month"] = pd.to_datetime(acq_tmp["acquisition_date"]).dt.to_period("M").dt.to_timestamp().dt.date
    monthly_new = acq_tmp.groupby(["month", "acquisition_channel"]).size().to_dict()

    # Actual DB attributed revenue per (date, campaign_id)
    placed = orders_df[orders_df["order_status"].isin(["Completed", "Returned", "RTO"]) & orders_df["campaign_id"].notna()].copy()
    daily_attr = placed.groupby(["order_date", "campaign_id"]).agg(
        db_orders=("order_id", "count"),
        db_rev=("gross_revenue", "sum"),
    ).to_dict("index")

    ms_rows = []
    ms_seq = 0
    monthly_spend_totals = {}

    for m_idx, m_d in enumerate(MONTHS):
        frac = m_idx / (len(MONTHS) - 1)
        m_days = [d for d in ALL_DAYS if d.year == m_d.year and d.month == m_d.month]
        for ch in ("Meta", "Google", "Influencers", "Affiliates"):
            n_new = monthly_new.get((m_d, ch), 0)
            c0, c1 = cac_curves[ch]
            target_cac = c0 + (c1 - c0) * frac
            # Add small realistic monthly noise
            target_cac *= float(rng.uniform(0.96, 1.04))
            m_spend = round(n_new * target_cac, 2)
            monthly_spend_totals[(m_d, ch)] = m_spend

            # Split m_spend across active (day, campaign) proportional to campaign weight
            slots = []
            swts = []
            for d in m_days:
                for cid, (c_ch, _, sd, ed, _, _, wt) in camp_weights.items():
                    if c_ch == ch and sd <= d <= ed:
                        slots.append((d, cid))
                        swts.append(wt * float(rng.uniform(0.85, 1.15)))
            w_arr = np.array(swts, dtype=float)
            alloc = np.round(m_spend * (w_arr / w_arr.sum()), 2)
            # Reconcile penny residual to last slot so month-channel sums EXACTLY
            alloc[-1] = round(alloc[-1] + (m_spend - alloc.sum()), 2)

            cpm0, cpm1 = cpm_curves[ch]
            cpm = (cpm0 + (cpm1 - cpm0) * frac)
            for (d, cid), sp in zip(slots, alloc):
                if sp <= 0:
                    continue
                impr = max(100, int((sp / (cpm * rng.uniform(0.90, 1.10))) * 1000))
                clicks = min(impr, max(1, int(impr * ctr_base[ch] * rng.uniform(0.85, 1.15))))
                stat = daily_attr.get((d.isoformat(), cid), {"db_orders": 0, "db_rev": 0.0})
                oa = over_attr[ch] * float(rng.uniform(0.94, 1.06))
                plat_conv = int(round(stat["db_orders"] * oa))
                plat_rev = round(stat["db_rev"] * oa, 2)
                ms_seq += 1
                ms_rows.append({
                    "spend_id": f"MS{ms_seq:06d}",
                    "spend_date": d.isoformat(),
                    "campaign_id": cid,
                    "channel": ch,
                    "spend": float(sp),
                    "impressions": impr,
                    "clicks": clicks,
                    "platform_reported_conversions": plat_conv,
                    "platform_reported_revenue": plat_rev,
                    "is_synthetic": 1,
                })

    ms_df = pd.DataFrame(ms_rows)

    # Back-fill customer_acquisition.attributed_cac so SUM(attributed_cac) == SUM(spend) EXACTLY per (month, channel)
    acq_df = acq_df.copy()
    acq_df["_m"] = pd.to_datetime(acq_df["acquisition_date"]).dt.to_period("M").dt.to_timestamp().dt.date
    for (m_d, ch), grp in acq_df.groupby(["_m", "acquisition_channel"]):
        if ch == "Organic/Direct":
            continue
        tot_sp = monthly_spend_totals.get((m_d, ch), 0.0)
        n = len(grp)
        base_cac = round(tot_sp / n, 2)
        vals = np.full(n, base_cac)
        vals[-1] = round(vals[-1] + (tot_sp - vals.sum()), 2)
        acq_df.loc[grp.index, "attributed_cac"] = vals
    acq_df = acq_df.drop(columns=["_m"])

    print(f"  Marketing Spend rows: {len(ms_df):,} | Total Spend: ₹{ms_df['spend'].sum():,.0f}")
    ch_sp = ms_df.groupby("channel")["spend"].sum().round(0).to_dict()
    print("  Spend by channel (₹):", ch_sp)
    print(f"  Recon: SUM(attributed_cac)={acq_df['attributed_cac'].sum():,.2f} vs SUM(spend)={ms_df['spend'].sum():,.2f}")
    return ms_df, acq_df


# =============================================================================
# STAGE F — Inventory & Operating Costs
# =============================================================================
def stage_f_inventory_opex(
    rng: np.random.Generator,
    products_df: pd.DataFrame,
    sku_meta: dict,
    orders_df: pd.DataFrame,
    oi_df: pd.DataFrame,
    del_df: pd.DataFrame,
):
    print("\n=== STAGE F: Inventory & Operating Costs ===")
    placed_ids = set(orders_df.loc[orders_df["order_status"].isin(["Completed", "Returned", "RTO"]), "order_id"])
    rto_ids = set(del_df.loc[del_df["delivery_status"] == "RTO", "order_id"])

    oi_p = oi_df[oi_df["order_id"].isin(placed_ids)].copy()
    oi_p = oi_p.merge(orders_df[["order_id", "order_date", "sales_channel"]], on="order_id", how="left")
    oi_p["month"] = pd.to_datetime(oi_p["order_date"]).dt.to_period("M").dt.to_timestamp().dt.date
    oi_p["is_rto"] = oi_p["order_id"].isin(rto_ids).astype(int)

    # Monthly SKU units sold & resalable RTO returns
    monthly_sold = oi_p.groupby(["month", "product_id"])["quantity"].sum().to_dict()
    monthly_rto_qty = oi_p[oi_p["is_rto"] == 1].groupby(["month", "product_id"])["quantity"].sum().to_dict()

    wh_shares = [("Mumbai Central", 0.45), ("Delhi Hub", 0.35), ("QComm Pool", 0.20)]
    cost_map = products_df.set_index("product_id")["unit_cost"].to_dict()

    inv_rows = []
    inv_seq = 0
    for pid in products_df["product_id"]:
        meta = sku_meta[pid]
        role = meta["role"]
        u_cost = cost_map[pid]
        for wh, share in wh_shares:
            opening = int(max(80, meta["base_wt"] * 95 * share * (1.8 if role == "slow_mover" else 1.0)))
            for m_d in MONTHS:
                if date(m_d.year, m_d.month, 28) < meta["launch"]:
                    continue
                sold_tot = monthly_sold.get((m_d, pid), 0)
                rto_tot = monthly_rto_qty.get((m_d, pid), 0)
                u_sold = int(round(sold_tot * share))
                u_ret_res = int(round(rto_tot * 0.85 * share))

                # Damage/expiry higher on slow-moving SKUs (P14)!
                dmg_rate = 0.065 if role == "slow_mover" else 0.006
                u_dmg = int(round(max(1 if role == "slow_mover" else 0, opening * dmg_rate)))
                u_dmg = min(u_dmg, opening + u_ret_res)

                # Stockout pattern on AquaShield Gel Sunscreen SKU010 in May 2025 & May 2026 (P14)
                stockout = 0
                if pid == "SKU010" and m_d.month == 5 and m_d.year in (2025, 2026):
                    stockout = int(rng.integers(9, 15))
                    u_recv = max(0, u_sold - opening + int(rng.integers(5, 35)))
                elif role == "slow_mover":
                    # Over-ordered slow inventory -> minimal replenishment but high closing stock
                    u_recv = int(max(0, round(u_sold * 0.90)))
                else:
                    target_close = int(max(60, u_sold * rng.uniform(0.75, 1.35)))
                    u_recv = max(0, target_close + u_sold + u_dmg - opening - u_ret_res)

                closing = opening + u_recv - u_sold + u_ret_res - u_dmg
                if closing < 0:
                    u_recv += (-closing)
                    closing = 0

                inv_seq += 1
                inv_rows.append({
                    "inventory_id": f"INV{inv_seq:06d}",
                    "snapshot_month": m_d.isoformat(),
                    "product_id": pid,
                    "warehouse": wh,
                    "opening_stock": opening,
                    "units_received": u_recv,
                    "units_sold": u_sold,
                    "units_returned_resalable": u_ret_res,
                    "units_damaged_expired": u_dmg,
                    "closing_stock": closing,
                    "stockout_days": stockout,
                    "inventory_value_cost": round(closing * u_cost, 2),
                    "is_synthetic": 1,
                })
                opening = closing

    inv_df = pd.DataFrame(inv_rows)

    # Operating Costs (11 subcategories x 24 months = 264 rows)
    # Monthly fixed overhead scales realistically with ₹32L–₹50L/mo Net Rev:
    # ~₹4.6L/mo (Dec 2024) -> ~₹8.4L/mo (Nov 2026), keeping Velora near break-even in Y2!
    opex_defs = [
        ("Salaries", "Leadership & Product", 112000, 1.00, 1.38, "Annual appraisal & product lead hire"),
        ("Salaries", "Brand & Marketing Team", 75000, 1.00, 1.75, "Added performance marketer"),
        ("Salaries", "Engineering & Analytics", 64000, 1.00, 1.85, "BI analyst & Shopify dev"),
        ("Salaries", "Ops & Customer Support", 52000, 1.00, 1.70, "Added CS reps for Diwali volume"),
        ("Rent & Warehousing", "Mumbai Office & Central WH", 42000, 1.00, 1.25, "Lease escalation"),
        ("Rent & Warehousing", "Delhi Hub 3PL Retainer", 16000, 1.00, 2.25, "Expanded North Hub Sep 2025"),
        ("Software & SaaS", "E-commerce, ERP & Analytics Stack", 22000, 1.00, 1.80, "Added BI & WMS tier Jan 2026"),
        ("Software & SaaS", "CRM, WhatsApp & Email Tools", 12000, 1.00, 1.95, "Scaled contact list"),
        ("Agency & Creative Retainers", "Design & Video Production", 18000, 1.00, 1.75, "UGC editing retainer"),
        ("Legal, Audit & Compliance", "GST, CA & Lab Testing", 9000, 1.00, 1.45, "Statutory compliance"),
        ("Other Overhead", "Utilities, Insurance & Misc", 8000, 1.00, 1.55, "Office & transit insurance"),
    ]
    opex_rows = []
    opx_seq = 0
    for m_idx, m_d in enumerate(MONTHS):
        frac = m_idx / (len(MONTHS) - 1)
        for cat, sub, base, s0, s1, note in opex_defs:
            # Step-like scale instead of perfectly linear
            step = s0 + (s1 - s0) * (0.0 if frac < 0.2 else (0.4 if frac < 0.55 else (0.75 if frac < 0.8 else 1.0)))
            amt = round(base * step * (1.0 + rng.uniform(-0.015, 0.015)), 2)
            opx_seq += 1
            opex_rows.append({
                "cost_id": f"OPX{opx_seq:05d}",
                "cost_month": m_d.isoformat(),
                "cost_category": cat,
                "cost_subcategory": sub,
                "cost_type": "Fixed",
                "amount": amt,
                "notes": note if m_idx in (0, 9, 13, 23) else None,
                "is_synthetic": 1,
            })
    opex_df = pd.DataFrame(opex_rows)

    print(f"  Inventory rows: {len(inv_df):,} | Stockout rows: {(inv_df['stockout_days']>0).sum()} | Closing Val (Nov 26): ₹{inv_df[inv_df['snapshot_month']=='2026-11-01']['inventory_value_cost'].sum():,.0f}")
    print(f"  Operating Costs: {len(opex_df)} rows | Total 24m Fixed: ₹{opex_df['amount'].sum():,.0f} | Dec24: ₹{opex_df[opex_df['cost_month']=='2024-12-01']['amount'].sum():,.0f} -> Nov26: ₹{opex_df[opex_df['cost_month']=='2026-11-01']['amount'].sum():,.0f}")
    return inv_df, opex_df


# =============================================================================
# STAGE G — Controlled Data Quality Realism Injections (Logged)
# =============================================================================
def stage_g_inject_dq(rng: np.random.Generator, tables: dict[str, pd.DataFrame]) -> tuple[dict[str, pd.DataFrame], dict]:
    print("\n=== STAGE G: Controlled Data Quality Injections ===")
    dq_log = {}

    city_variants = {
        "Bengaluru": ["Bangalore", "bengaluru ", "BLR", "bangalore"],
        "Mumbai": ["Bombay", "mumbai ", "MUM"],
        "Delhi NCR": ["New Delhi", "Delhi", "delhi ncr ", "DEL"],
        "Kolkata": ["Calcutta", "kolkata "],
        "Chennai": ["Madras", "chennai "],
        "Lucknow": ["lucknow ", "LKO"],
        "Jaipur": ["jaipur "],
    }

    def messy_city(series: pd.Series, rate: float) -> tuple[pd.Series, int]:
        s = series.copy()
        idxs = [i for i, v in enumerate(s) if v in city_variants]
        pick = rng.choice(idxs, size=min(len(idxs), int(len(s) * rate)), replace=False)
        for idx in pick:
            s.iat[idx] = str(rng.choice(city_variants[s.iat[idx]]))
        return s, int(len(pick))

    # 1. customers
    c = tables["customers"].copy()
    n_age = int(len(c) * 0.06); c.loc[rng.choice(c.index, n_age, replace=False), "age_group"] = None
    n_gen = int(len(c) * 0.04); c.loc[rng.choice(c.index, n_gen, replace=False), "gender"] = None
    n_pin = int(len(c) * 0.03); c.loc[rng.choice(c.index, n_pin, replace=False), "pincode"] = None
    n_st = int(len(c) * 0.005); c.loc[rng.choice(c.index, n_st, replace=False), "state"] = None
    c["city"], n_ccity = messy_city(c["city"], 0.025)
    tables["customers"] = c
    dq_log["customers"] = {"age_group_nulls": n_age, "gender_nulls": n_gen, "pincode_nulls": n_pin, "state_nulls": n_st, "city_variants": n_ccity}

    # 2. customer_acquisition
    ca = tables["customer_acquisition"].copy()
    n_utm = int(len(ca) * 0.05); ca.loc[rng.choice(ca.index, n_utm, replace=False), "utm_source"] = None
    tables["customer_acquisition"] = ca
    dq_log["customer_acquisition"] = {"utm_source_nulls": n_utm}

    # 3. orders
    o = tables["orders"].copy()
    o["shipping_city"], n_ocity = messy_city(o["shipping_city"], 0.025)
    n_ost = int(len(o) * 0.003); o.loc[rng.choice(o.index, n_ost, replace=False), "shipping_state"] = None
    null_disc_idx = o.index[o["discount_code"].isna()]
    n_ph = int(len(o) * 0.008)
    ph_pick = rng.choice(null_disc_idx, size=min(len(null_disc_idx), n_ph), replace=False)
    o.loc[ph_pick, "discount_code"] = rng.choice(["n/a", "-", "  "], size=len(ph_pick))
    # Header +/- Re. 1 rounding drift on 0.5% of discounted placed orders
    cand_drift = o.index[(o["discount_amount"] >= 5.0) & (o["order_status"].isin(["Completed", "Returned", "RTO"]))]
    n_drift = int(len(o) * 0.005)
    dr_pick = rng.choice(cand_drift, size=min(len(cand_drift), n_drift), replace=False)
    delta = rng.choice([-1.00, 1.00], size=len(dr_pick))
    o.loc[dr_pick, "discount_amount"] = np.round(o.loc[dr_pick, "discount_amount"] + delta, 2)
    o.loc[dr_pick, "gross_revenue"] = np.round(o.loc[dr_pick, "gmv"] - o.loc[dr_pick, "discount_amount"], 2)
    tables["orders"] = o
    dq_log["orders"] = {"shipping_city_variants": n_ocity, "shipping_state_nulls": n_ost, "discount_placeholder_strings": int(len(ph_pick)), "header_1inr_rounding_drift": int(len(dr_pick))}

    # 4. Exact duplicate rows
    oi = tables["order_items"]
    n_oi_dup = int(len(oi) * 0.0015)
    tables["order_items"] = pd.concat([oi, oi.sample(n=n_oi_dup, random_state=SEED)], ignore_index=True)
    ms = tables["marketing_spend"]
    n_ms_dup = int(len(ms) * 0.0020)
    tables["marketing_spend"] = pd.concat([ms, ms.sample(n=n_ms_dup, random_state=SEED)], ignore_index=True)
    pt = tables["payment_transactions"]
    n_pt_dup = int(len(pt) * 0.0010)
    tables["payment_transactions"] = pd.concat([pt, pt.sample(n=n_pt_dup, random_state=SEED)], ignore_index=True)
    dq_log["duplicates"] = {"order_items": n_oi_dup, "marketing_spend": n_ms_dup, "payment_transactions": n_pt_dup}

    # 5. deliveries missing actual_delivery_date on rare Delivered rows
    dl = tables["deliveries"].copy()
    del_idx = dl.index[dl["delivery_status"] == "Delivered"]
    n_dd = int(len(dl) * 0.002)
    dl.loc[rng.choice(del_idx, n_dd, replace=False), "actual_delivery_date"] = None
    tables["deliveries"] = dl
    dq_log["deliveries"] = {"delivered_actual_date_nulls": n_dd}

    # 6. returns rare pre-delivery timestamp typo (1–3 days early)
    rt = tables["returns"].copy()
    phys_idx = rt.index[rt["order_item_id"].notna()]
    n_early = max(1, int(len(rt) * 0.001))
    early_pick = rng.choice(phys_idx, size=min(len(phys_idx), n_early), replace=False)
    for idx in early_pick:
        d_req = date.fromisoformat(rt.at[idx, "return_request_date"])
        rt.at[idx, "return_request_date"] = (d_req - timedelta(days=int(rng.integers(3, 12)))).isoformat()
    n_goodwill = int(rt["order_item_id"].isna().sum())
    tables["returns"] = rt
    dq_log["returns"] = {"pre_delivery_ticket_glitches": int(len(early_pick)), "goodwill_refunds_no_return": n_goodwill}

    for k, v in dq_log.items():
        print(f"  DQ {k}: {v}")
    return tables, dq_log


def main():
    print("Velora Beauty Synthetic Data Generator | SEED =", SEED, f"| Window: {START_DATE} to {END_DATE}")
    print("NOTICE: SYNTHETIC DATA, NOT REAL COMPANY RESULTS.")
    rng = np.random.default_rng(SEED)

    products_df, sku_meta, campaigns_df, camp_weights, city_df = stage_a_reference(rng)
    customers_df, acq_df, cust_meta = stage_b_customers(rng, city_df, camp_weights)
    orders_df, oi_df, del_df, ret_df, pay_df, first_order_ids = stage_c_e_transactions(rng, cust_meta, sku_meta, camp_weights)
    acq_df["first_order_id"] = acq_df["customer_id"].map(first_order_ids)
    ms_df, acq_df = stage_d_marketing_spend(rng, acq_df, orders_df, camp_weights)
    inv_df, opex_df = stage_f_inventory_opex(rng, products_df, sku_meta, orders_df, oi_df, del_df)

    tables = {
        "products": products_df,
        "marketing_campaigns": campaigns_df,
        "customers": customers_df,
        "customer_acquisition": acq_df,
        "orders": orders_df,
        "order_items": oi_df,
        "marketing_spend": ms_df,
        "deliveries": del_df,
        "returns": ret_df,
        "payment_transactions": pay_df,
        "inventory": inv_df,
        "operating_costs": opex_df,
    }

    tables, dq_log = stage_g_inject_dq(rng, tables)

    print("\n=== Writing CSVs to data/raw/ ===")
    row_counts = {}
    for name, df in tables.items():
        out = RAW_DIR / f"{name}.csv"
        df.to_csv(out, index=False, encoding="utf-8")
        row_counts[name] = len(df)
        print(f"  {out.name:28s} {len(df):>9,} rows ({out.stat().st_size/1024/1024:.2f} MB)")

    meta_log = {
        "synthetic_disclaimer": "SYNTHETIC DATA, NOT REAL COMPANY RESULTS.",
        "seed": SEED,
        "window_start": START_DATE.isoformat(),
        "window_end": END_DATE.isoformat(),
        "row_counts": row_counts,
        "dq_injections": dq_log,
    }
    (RAW_DIR / "_dq_injection_log.json").write_text(json.dumps(meta_log, indent=2), encoding="utf-8")
    print("\nDone. All 12 CSVs + _dq_injection_log.json written.")


if __name__ == "__main__":
    main()
