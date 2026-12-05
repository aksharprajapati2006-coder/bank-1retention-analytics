"""Shared analytics logic for the Customer Engagement & Retention project."""
import pandas as pd
import numpy as np

BINARY_COLS = ["HasCrCard", "IsActiveMember", "Exited"]
REQUIRED = ["CustomerId", "CreditScore", "Geography", "Gender", "Age", "Tenure",
            "Balance", "NumOfProducts", "HasCrCard", "IsActiveMember",
            "EstimatedSalary", "Exited"]


def load_data(path_or_buffer):
    df = pd.read_csv(path_or_buffer)
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    return df


def validate(df):
    """Return a list of (check, passed, detail) tuples."""
    out = []
    out.append(("No missing values", df[REQUIRED].isna().sum().sum() == 0,
                f"{int(df[REQUIRED].isna().sum().sum())} nulls"))
    out.append(("CustomerId unique", df.CustomerId.is_unique,
                f"{int(df.CustomerId.duplicated().sum())} duplicates"))
    for c in BINARY_COLS:
        out.append((f"{c} is binary (0/1)", set(df[c].unique()) <= {0, 1},
                    f"values: {sorted(df[c].unique().tolist())}"))
    out.append(("NumOfProducts in 1-4", df.NumOfProducts.between(1, 4).all(),
                f"values: {sorted(df.NumOfProducts.unique().tolist())}"))
    out.append(("Balance non-negative", (df.Balance >= 0).all(), f"min {df.Balance.min():.2f}"))
    out.append(("Salary positive", (df.EstimatedSalary > 0).all(), f"min {df.EstimatedSalary.min():.2f}"))
    out.append(("Geography in France/Spain/Germany",
                set(df.Geography.unique()) <= {"France", "Spain", "Germany"},
                f"{sorted(df.Geography.unique().tolist())}"))
    out.append(("Churn rate plausible (5-50%)", 0.05 < df.Exited.mean() < 0.5,
                f"{df.Exited.mean():.2%}"))
    return out


def add_features(df, balance_q=0.75):
    """Add engagement profiles, premium flags, salary-balance ratio, RSI."""
    d = df.copy()
    bal_thr = d.loc[d.Balance > 0, "Balance"].quantile(balance_q)
    d["HighBalance"] = (d.Balance >= bal_thr).astype(int)
    d["Active"] = d.IsActiveMember.map({1: "Active", 0: "Inactive"})
    d["ProductTier"] = np.where(d.NumOfProducts == 1, "Single product",
                         np.where(d.NumOfProducts == 2, "Two products", "3+ products"))

    def profile(r):
        if r.IsActiveMember == 0 and r.HighBalance == 1:
            return "Inactive high-balance"
        if r.IsActiveMember == 0:
            return "Inactive disengaged"
        if r.NumOfProducts == 1:
            return "Active but low-product"
        return "Active engaged"
    d["EngagementProfile"] = d.apply(profile, axis=1)

    d["BalanceSalaryRatio"] = d.Balance / d.EstimatedSalary
    # mismatch: large balance relative to salary but customer is inactive
    d["SalaryBalanceMismatch"] = ((d.BalanceSalaryRatio > 1.5) & (d.IsActiveMember == 0)).astype(int)
    d["AtRiskPremium"] = ((d.HighBalance == 1) & (d.IsActiveMember == 0)).astype(int)

    # Relationship Strength Index (0-100); product score calibrated on observed churn
    prod_score = d.NumOfProducts.map({1: 0.5, 2: 1.0, 3: 0.25, 4: 0.0})
    d["RSI"] = (40 * d.IsActiveMember + 30 * prod_score
                + 10 * d.HasCrCard + 20 * (d.Tenure / 10)).round(1)
    d["RSITier"] = pd.cut(d.RSI, [-1, 40, 60, 80, 101],
                          labels=["Weak (0-40)", "Moderate (40-60)", "Strong (60-80)", "Very strong (80+)"])
    return d, bal_thr


def churn_by(d, col):
    g = d.groupby(col, observed=True).Exited.agg(ChurnRate="mean", Customers="count", Churned="sum")
    g["ChurnRate"] = (g.ChurnRate * 100).round(2)
    return g.reset_index()


def kpis(d):
    act = d[d.IsActiveMember == 1].Exited.mean()
    ina = d[d.IsActiveMember == 0].Exited.mean()
    hb = d[d.HighBalance == 1]
    hb_in = hb[hb.IsActiveMember == 0]
    cc = d[d.HasCrCard == 1].Exited.mean()
    ncc = d[d.HasCrCard == 0].Exited.mean()
    multi = d[d.NumOfProducts >= 2]
    return {
        "Overall Churn Rate": d.Exited.mean(),
        "Active Churn": act, "Inactive Churn": ina,
        "Engagement Retention Ratio": (ina / act) if act else np.nan,
        "Product Depth Index (single / 2-product churn)": (d[d.NumOfProducts == 1].Exited.mean() / d[d.NumOfProducts == 2].Exited.mean()) if (d.NumOfProducts == 2).any() and d[d.NumOfProducts == 2].Exited.mean() > 0 else np.nan,
        "3+ Product Churn": d[d.NumOfProducts >= 3].Exited.mean() if (d.NumOfProducts >= 3).any() else np.nan,
        "Single-product Churn": d[d.NumOfProducts == 1].Exited.mean(),
        "2-product Churn": d[d.NumOfProducts == 2].Exited.mean(),
        "High-Balance Disengagement Rate": (len(hb_in) / len(hb)) if len(hb) else np.nan,
        "High-Balance Disengaged Churn": hb_in.Exited.mean() if len(hb_in) else np.nan,
        "Credit Card Stickiness Score": (ncc - cc) if not np.isnan(cc) and not np.isnan(ncc) else np.nan,
        "Avg Relationship Strength Index": d.RSI.mean(),
    }
