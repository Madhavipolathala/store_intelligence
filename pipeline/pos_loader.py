# pipeline/pos_loader.py
import pandas as pd
import os
from datetime import datetime


class POSLoader:
    def __init__(self, csv_path: str = "data/pos_transactions.csv"):
        self.csv_path = csv_path
        self._df = None

    def _load(self):
        if self._df is not None:
            return self._df
        if not os.path.exists(self.csv_path):
            return None
        df = pd.read_csv(self.csv_path)
        df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
        # Try to parse a timestamp column — adapt column name to match actual CSV
        for col in ["timestamp", "date", "transaction_time", "time"]:
            if col in df.columns:
                df["parsed_time"] = pd.to_datetime(df[col], errors="coerce")
                break
        self._df = df
        return df

    def hourly_correlation(self):
        df = self._load()
        if df is None or "parsed_time" not in df.columns:
            return []

        df["hour"] = df["parsed_time"].dt.floor("H")

        # Adapt column names to match actual CSV
        amount_col = next((c for c in df.columns if "amount" in c or "revenue" in c or "total" in c), None)
        agg = {"transaction_id": "count"} if "transaction_id" in df.columns else {df.columns[0]: "count"}
        if amount_col:
            agg[amount_col] = "sum"

        grouped = df.groupby("hour").agg(agg).reset_index()

        result = []
        for _, row in grouped.iterrows():
            result.append({
                "hour": str(row["hour"]),
                "footfall": 0,  # joined in dashboard with /analytics/hourly
                "transactions": int(list(row)[1]),
                "revenue": float(row[amount_col]) if amount_col else 0.0
            })
        return result