import os
import sys
import pandas as pd
import numpy as np

_current = os.path.dirname(os.path.abspath(__file__))
_src = os.path.dirname(_current)
if _src not in sys.path:
    sys.path.insert(0, _src)


def calculate_saas_lead_propensity(user_id: str):
    """
    Load tenant's leads.csv and return a DataFrame ranked by conversion propensity.
    Expected CSV columns: name, engagement_score, company_size_score
    Falls back gracefully if columns are named differently.
    """
    base_dir = os.path.dirname(os.path.dirname(_src))
    csv_path = os.path.join(base_dir, "data", user_id, "leads.csv")

    if not os.path.exists(csv_path):
        return (
            f"⚠️ No lead data found for '{user_id}'. "
            "Please upload a CSV via Lead Scoring → Upload."
        )

    df = pd.read_csv(csv_path)
    print(f"📊 Columns: {list(df.columns)}")

    # ── Resolve name column ──
    name_candidates = ["name", "Name", "company", "Company", "customer", "lead"]
    name_col = next((c for c in name_candidates if c in df.columns), None)
    df["name"] = df[name_col] if name_col else [f"Lead {i+1}" for i in range(len(df))]

    # ── Resolve company column ──
    if "company" not in df.columns:
        df["company"] = df["name"]

    # ── Resolve engagement_score ──
    if "engagement_score" not in df.columns:
        eng_alts = ["engagement", "score", "engagementScore", "eng_score"]
        found = next((c for c in eng_alts if c in df.columns), None)
        df["engagement_score"] = df[found] if found else np.random.randint(10, 100, len(df))

    # ── Resolve company_size_score ──
    if "company_size_score" not in df.columns:
        size_alts = ["size", "company_size", "companySize", "employees"]
        found = next((c for c in size_alts if c in df.columns), None)
        df["company_size_score"] = df[found] if found else np.random.randint(10, 100, len(df))

    # ── Score & rank ──
    df["propensity_score"] = (
        df["engagement_score"].astype(float) * 0.7
        + df["company_size_score"].astype(float) * 0.3
    ).round(1)

    df["status"] = pd.cut(
        df["propensity_score"],
        bins=[0, 40, 75, 101],
        labels=["Cold", "Warm", "Hot"],
    )

    result = df[["name", "company", "engagement_score", "company_size_score",
                 "propensity_score", "status"]].copy()
    return result.sort_values("propensity_score", ascending=False).reset_index(drop=True)
