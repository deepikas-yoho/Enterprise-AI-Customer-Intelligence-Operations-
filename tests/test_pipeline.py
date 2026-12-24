import pandas as pd
import requests
from ingestion.pipeline import APIEnricher, DataCleaner


def test_customers_deduplicated_and_normalised():
    df = pd.DataFrame({"customer_id": [1, 1], "region": [" EAST", " EAST"],
                       "signup_date": ["2026-01-01"] * 2})
    out = DataCleaner().customers(df)
    assert len(out) == 1 and out.region.iloc[0] == "East"


def test_api_timeout_returns_none(monkeypatch):
    def boom(*a, **k):
        raise requests.Timeout()
    monkeypatch.setattr(requests, "get", boom)
    assert APIEnricher().usd_to_inr() is None
