"""Build the dataset, save 5 charts and a summary report."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ingestion.pipeline import DataLoader, build_dataset

out = Path("reports"); out.mkdir(exist_ok=True)
data, sales = build_dataset()


def save(name, title, x, y):
    plt.title(title); plt.xlabel(x); plt.ylabel(y)
    plt.tight_layout(); plt.savefig(out / f"{name}.png"); plt.close()


sales.groupby(sales.sale_date.dt.month)["amount"].sum().plot(kind="line", marker="o")
save("monthly_revenue", "Monthly revenue", "Month", "USD")
data.groupby("region")["churn"].mean().plot(kind="bar")
save("churn_by_region", "Churn rate by region", "Region", "Churn rate")
data["monthly_fee"].plot(kind="hist", bins=30)
save("fee_histogram", "Monthly fee distribution", "Fee (USD)", "Customers")
plt.scatter(data.tenure_months, data.revenue, s=8)
save("tenure_revenue", "Tenure vs revenue", "Tenure (months)", "Revenue (USD)")
data.groupby("support_tickets")["churn"].mean().plot(kind="bar")
save("churn_by_tickets", "Churn rate by ticket count", "Support tickets", "Churn rate")

# outer join: keeps customers without tickets and tickets without customers
outer = data.merge(DataLoader().load("tickets.json"), on="customer_id", how="outer")
data.to_csv(out / "clean_customers.csv", index=False)
(out / "summary.txt").write_text(
    f"Customers: {len(data)}\nChurn rate: {data.churn.mean():.1%}\n"
    f"Total revenue (USD): {data.revenue.sum():,.0f}\n"
    f"Missing monthly_fee: {data.monthly_fee.isna().sum()}\n"
    f"Customers without tickets: {outer.ticket_id.isna().sum()}\n\n{data.describe().round(2)}\n")
print((out / "summary.txt").read_text()[:200])
