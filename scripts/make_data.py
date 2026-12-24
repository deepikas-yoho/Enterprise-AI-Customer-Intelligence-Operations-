"""Create synthetic, deliberately messy sample data."""
import json
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
raw = Path("data/raw"); raw.mkdir(parents=True, exist_ok=True)
n = 1000
ids = np.arange(1, n + 1)
tenure = rng.integers(1, 72, n)
fee = rng.normal(70, 20, n).round(2)
tickets = rng.poisson(2, n)
p = 1 / (1 + np.exp(-(-1 + 0.5 * tickets - 0.05 * tenure + 0.01 * fee)))
cust = pd.DataFrame({
    "customer_id": ids, "region": rng.choice(["north", "South ", "EAST", "west"], n),
    "signup_date": pd.Timestamp("2026-12-01") - pd.to_timedelta(tenure * 30, unit="D"),
    "tenure_months": tenure, "monthly_fee": fee, "support_tickets": tickets,
    "manager_id": rng.integers(1, 21, n), "churn": rng.binomial(1, p)})
cust.loc[rng.choice(n, 50, replace=False), "monthly_fee"] = np.nan
pd.concat([cust, cust.head(20)]).to_csv(raw / "customers.csv", index=False)

m = 5000
pd.DataFrame({
    "sale_id": range(m), "customer_id": rng.choice(ids[:950], m),
    "sale_date": pd.Timestamp("2026-01-01") + pd.to_timedelta(rng.integers(0, 334, m), unit="D"),
    "amount": rng.gamma(2, 60, m).round(2).astype(str)}).to_excel(raw / "sales.xlsx", index=False)

pd.DataFrame({"manager_id": range(1, 23), "manager_name": [f"Manager {i}" for i in range(1, 23)]}
             ).to_csv(raw / "employees.csv", index=False)

issues = [("billing", "I was charged twice, please refund $49"), ("technical", "The app crashes on login"),
          ("account", "I cannot reset my password"), ("cancellation", "I want to cancel my plan")]
rows = []
for i in range(600):
    cat, text = issues[rng.integers(4)]
    rows.append({"ticket_id": i, "customer_id": int(rng.choice(ids)), "category": cat, "text": text})
(raw / "tickets.json").write_text(json.dumps(rows))
print("Sample data written to", raw)
