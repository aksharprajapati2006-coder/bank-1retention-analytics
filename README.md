# Customer Engagement & Product Utilization Analytics for Retention Strategy

Unified Mentor project. Analyses 10,000 European bank customers (France, Spain, Germany) to show how
**engagement and product depth** drive churn, and flags high-value customers who are quietly disengaging.

## Project structure
```
bank-retention/
├── app.py                # Streamlit dashboard
├── utils.py              # validation, features, KPIs (shared logic)
├── requirements.txt
├── data/European_Bank.csv
├── reports/research_paper.md
├── reports/executive_summary.md
├── .streamlit/config.toml
└── .gitignore
```

## Run locally
```bash
python -m venv venv
venv\Scripts\activate          # Windows   (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
streamlit run app.py
```
Open https://g4zqgmpg6awjso8s7fp8q7.streamlit.app/.

## Push to GitHub
1. Create an empty repo on github.com (e.g. `bank-retention-analytics`), no README.
2. In the project folder:
```bash
git init
git add .
git commit -m "Initial commit: bank retention analytics"
git branch -M main
git remote add origin https://github.com/<your-username>/bank-retention-analytics.git
git push -u origin main
```

## Deploy (free) on Streamlit Community Cloud
1. Go to https://share.streamlit.io and sign in with GitHub.
2. Click **Create app** -> choose your repo, branch `main`, main file `app.py`.
3. Click **Deploy**. You get a public URL like `https://<name>.streamlit.app`. Put it in this README and your submission.

## Key findings
- Inactive members churn 26.9% vs 14.3% for active (1.88x).
- 2 products = 7.6% churn; 1 product = 27.7%; 3+ products = 85.9%.
- 49% of high-balance customers are inactive; their churn is 30.6%.
- Germany churns at 32.4% vs about 16% in France/Spain.
- Credit card ownership makes almost no difference (20.2% vs 20.8%).
