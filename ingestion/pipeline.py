"""Object-oriented load -> clean -> enrich -> merge."""
import logging
from pathlib import Path
import pandas as pd
import requests

log = logging.getLogger(__name__)


class DataLoader:
    def __init__(self, folder="data/raw"):
        self.folder = Path(folder)

    def load(self, name: str) -> pd.DataFrame:
        path = self.folder / name
        readers = {".csv": pd.read_csv, ".xlsx": pd.read_excel, ".json": pd.read_json}
        if path.suffix not in readers:
            raise ValueError(f"Unsupported file type: {path.suffix}")
        return readers[path.suffix](path)


class DataCleaner:
    """Rule-based cleaning only. Imputation is left to the ML pipeline to avoid leakage."""

    def customers(self, df):
        df = df.drop_duplicates(subset="customer_id").copy()
        df["region"] = df["region"].str.strip().str.title()
        df["signup_date"] = pd.to_datetime(df["signup_date"], errors="coerce")
        return df

    def sales(self, df):
        df = df.drop_duplicates(subset="sale_id").copy()
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
        df["sale_date"] = pd.to_datetime(df["sale_date"], errors="coerce")
        return df.dropna(subset=["amount", "sale_date"])


class APIEnricher:
    URL = "https://open.er-api.com/v6/latest/USD"

    def usd_to_inr(self, timeout=5):
        try:
            r = requests.get(self.URL, timeout=timeout)
            r.raise_for_status()
            return float(r.json()["rates"]["INR"])
        except (requests.RequestException, KeyError, ValueError) as exc:
            log.warning("Exchange rate unavailable: %s", exc)
            return None


def build_dataset(loader=None, enricher=None):
    loader, cleaner = loader or DataLoader(), DataCleaner()
    cust = cleaner.customers(loader.load("customers.csv"))
    sales = cleaner.sales(loader.load("sales.xlsx"))
    totals = sales.groupby("customer_id", as_index=False).agg(
        revenue=("amount", "sum"), orders=("amount", "size"))
    data = cust.merge(totals, on="customer_id", how="left")          # keep every customer
    data[["revenue", "orders"]] = data[["revenue", "orders"]].fillna(0)
    data = data.merge(loader.load("employees.csv"), on="manager_id", how="inner")
    rate = (enricher or APIEnricher()).usd_to_inr()
    data["revenue_inr"] = data["revenue"] * rate if rate else float("nan")
    return data, sales
