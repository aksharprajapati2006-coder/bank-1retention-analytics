"""Streamlit dashboard: Customer Engagement & Product Utilization Analytics."""
import pandas as pd
import plotly.express as px
import streamlit as st
from utils import load_data, validate, add_features, churn_by, kpis

st.set_page_config(page_title="Bank Retention Analytics", page_icon="🏦", layout="wide")


@st.cache_data
def get_data(source):
    return load_data(source)


# ---------------- Sidebar: data + filters ----------------
st.sidebar.title("🏦 Retention Analytics")
upload = st.sidebar.file_uploader("Upload CSV (optional)", type="csv")
raw = get_data(upload if upload else "data/European_Bank.csv")
full, BAL_THR = add_features(raw)          # thresholds computed on the full portfolio

st.sidebar.header("Filters")
geo = st.sidebar.multiselect("Geography", sorted(full.Geography.unique()), default=sorted(full.Geography.unique()))
gen = st.sidebar.multiselect("Gender", sorted(full.Gender.unique()), default=sorted(full.Gender.unique()))
act = st.sidebar.radio("Engagement", ["All", "Active only", "Inactive only"])
prod = st.sidebar.slider("Number of products", 1, 4, (1, 4))
bal = st.sidebar.slider("Balance range (€)", 0, int(full.Balance.max()), (0, int(full.Balance.max())), step=5000)
sal = st.sidebar.slider("Salary range (€)", 0, int(full.EstimatedSalary.max()), (0, int(full.EstimatedSalary.max())), step=5000)

df = full[full.Geography.isin(geo) & full.Gender.isin(gen)
          & full.NumOfProducts.between(*prod)
          & full.Balance.between(*bal) & full.EstimatedSalary.between(*sal)]
if act == "Active only":
    df = df[df.IsActiveMember == 1]
elif act == "Inactive only":
    df = df[df.IsActiveMember == 0]

st.title("Customer Engagement & Product Utilization Analytics")
st.caption("Retention strategy through behaviour and relationship strength, not demographics.")
if df.empty:
    st.warning("No customers match the current filters.")
    st.stop()

k = kpis(df)
c = st.columns(5)
c[0].metric("Customers", f"{len(df):,}")
c[1].metric("Churn rate", f"{k['Overall Churn Rate']:.1%}")
c[2].metric("Engagement Retention Ratio", f"{k['Engagement Retention Ratio']:.2f}x" if pd.notna(k['Engagement Retention Ratio']) else "n/a")
c[3].metric("High-Balance Disengagement", f"{k['High-Balance Disengagement Rate']:.1%}" if pd.notna(k['High-Balance Disengagement Rate']) else "n/a")
c[4].metric("Avg Relationship Strength", f"{k['Avg Relationship Strength Index']:.1f}/100")

t1, t2, t3, t4, t5, t6 = st.tabs(["Data validation", "Engagement vs churn", "Product utilization",
                                   "High-value disengaged", "Retention strength", "KPIs"])

with t1:
    st.subheader("Data ingestion & validation (full dataset)")
    v = pd.DataFrame(validate(raw), columns=["Check", "Passed", "Detail"])
    v["Passed"] = v["Passed"].map({True: "✅", False: "❌"})
    st.dataframe(v, use_container_width=True, hide_index=True)
    st.write(f"Rows: {len(raw):,} | Columns: {raw.shape[1]}")
    st.dataframe(raw.head(20), use_container_width=True)

with t2:
    st.subheader("Engagement profiles and churn")
    a, b = st.columns(2)
    g = churn_by(df, "EngagementProfile")
    a.plotly_chart(px.bar(g, x="EngagementProfile", y="ChurnRate", text="ChurnRate", color="ChurnRate",
                          color_continuous_scale="Reds", title="Churn rate (%) by engagement profile"),
                   use_container_width=True)
    pie = df.EngagementProfile.value_counts().reset_index()
    pie.columns = ["EngagementProfile", "Customers"]
    b.plotly_chart(px.pie(pie, names="EngagementProfile", values="Customers", hole=.45,
                          title="Customer mix by profile"), use_container_width=True)
    st.plotly_chart(px.bar(churn_by(df, "Active"), x="Active", y="ChurnRate", text="ChurnRate",
                           title="Active vs inactive churn (%)"), use_container_width=True)
    st.dataframe(g, use_container_width=True, hide_index=True)

with t3:
    st.subheader("Product depth vs churn")
    a, b = st.columns(2)
    g = churn_by(df, "NumOfProducts")
    a.plotly_chart(px.bar(g, x="NumOfProducts", y="ChurnRate", text="ChurnRate", color="ChurnRate",
                          color_continuous_scale="Reds", title="Churn rate (%) by number of products"),
                   use_container_width=True)
    b.plotly_chart(px.bar(churn_by(df, "ProductTier"), x="ProductTier", y="ChurnRate", text="ChurnRate",
                          title="Single vs multi-product churn (%)"), use_container_width=True)
    cross = df.groupby(["NumOfProducts", "Active"]).Exited.mean().mul(100).round(1).reset_index()
    st.plotly_chart(px.bar(cross, x="NumOfProducts", y="Exited", color="Active", barmode="group",
                           labels={"Exited": "Churn %"}, title="Products x engagement"),
                    use_container_width=True)
    cc = churn_by(df, "HasCrCard")
    cc["HasCrCard"] = cc["HasCrCard"].map({1: "Has credit card", 0: "No credit card"})
    st.plotly_chart(px.bar(cc, x="HasCrCard", y="ChurnRate", text="ChurnRate",
                           title="Credit card ownership vs churn (%)"), use_container_width=True)
    st.info("Pattern to look for: 2 products is the sweet spot; 3+ products show very high churn, "
            "so deeper bundling is not automatically better.")

with t4:
    st.subheader("High-value disengaged customer detector")
    st.caption(f"Default 'high balance' = top quartile of non-zero balances (≥ €{BAL_THR:,.0f}).")
    x, y, z = st.columns(3)
    min_bal = x.number_input("Minimum balance (€)", 0, int(full.Balance.max()), int(BAL_THR), step=5000)
    min_sal = y.number_input("Minimum salary (€)", 0, int(full.EstimatedSalary.max()), 0, step=5000)
    only_active0 = z.checkbox("Inactive members only", value=True)
    hv = df[(df.Balance >= min_bal) & (df.EstimatedSalary >= min_sal)]
    if only_active0:
        hv = hv[hv.IsActiveMember == 0]
    m1, m2, m3 = st.columns(3)
    m1.metric("Flagged customers", f"{len(hv):,}")
    m2.metric("Churn rate of flagged", f"{hv.Exited.mean():.1%}" if len(hv) else "n/a")
    m3.metric("Balance at stake (€)", f"{hv.Balance.sum():,.0f}")
    st.plotly_chart(px.scatter(df.sample(min(len(df), 3000), random_state=1), x="EstimatedSalary", y="Balance",
                               color="EngagementProfile", opacity=.6,
                               title="Salary vs balance by engagement profile"), use_container_width=True)
    st.write("**Salary–balance mismatch**: balance > 1.5x salary while inactive.")
    st.write(f"Customers matching: {int(df.SalaryBalanceMismatch.sum()):,}")
    cols = ["CustomerId", "Surname", "Geography", "Age", "Tenure", "Balance", "EstimatedSalary",
            "NumOfProducts", "RSI", "Exited"]
    st.dataframe(hv.sort_values("Balance", ascending=False)[cols].head(500), use_container_width=True, hide_index=True)
    st.download_button("Download flagged list (CSV)", hv[cols].to_csv(index=False).encode(),
                       "at_risk_premium_customers.csv", "text/csv")

with t5:
    st.subheader("Retention strength scoring")
    st.caption("Relationship Strength Index (0-100) = 40·Active + 30·ProductScore (2 products=1, 1=.5, 3=.25, 4=0) "
               "+ 10·CreditCard + 20·(Tenure/10).")
    a, b = st.columns(2)
    g = churn_by(df, "RSITier")
    a.plotly_chart(px.bar(g, x="RSITier", y="ChurnRate", text="ChurnRate", color="ChurnRate",
                          color_continuous_scale="Reds", title="Churn (%) by RSI tier"), use_container_width=True)
    b.plotly_chart(px.histogram(df, x="RSI", color="Active", nbins=30, barmode="overlay", opacity=.6,
                                title="RSI distribution"), use_container_width=True)
    sticky = df[(df.IsActiveMember == 1) & (df.NumOfProducts == 2)]
    st.write(f"**Sticky customers** (active + exactly 2 products): {len(sticky):,} customers, "
             f"churn {sticky.Exited.mean():.1%}" if len(sticky) else "No sticky customers in this filter.")
    heat = df.groupby(["NumOfProducts", "IsActiveMember"]).Exited.mean().mul(100).round(1).unstack()
    st.plotly_chart(px.imshow(heat, text_auto=True, color_continuous_scale="Reds", aspect="auto",
                              labels=dict(x="IsActiveMember", y="NumOfProducts", color="Churn %"),
                              title="Churn % heatmap: products x activity"), use_container_width=True)

with t6:
    st.subheader("Key performance indicators")
    kd = pd.DataFrame({"KPI": list(k.keys()), "Value": [round(float(v), 4) if pd.notna(v) else None for v in k.values()]})
    st.dataframe(kd, use_container_width=True, hide_index=True)
