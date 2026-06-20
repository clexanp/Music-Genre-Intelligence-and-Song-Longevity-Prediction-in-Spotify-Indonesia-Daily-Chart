from __future__ import annotations
from pathlib import Path
import pandas as pd

NUMERIC_COLUMNS = ["Days", "T10", "Peak_Rank", "Peak_Count", "PkStreams", "Total", "Dataset_Rank"]

def load_dataset(path: str | Path) -> pd.DataFrame:
    return pd.read_csv(path)

def clean_dataset(data: pd.DataFrame) -> pd.DataFrame:
    data = data.copy()
    if "Industry_Label" not in data.columns and "Genre_Group" in data.columns:
        data["Industry_Label"] = data["Genre_Group"]
    if "Genre_Group" not in data.columns and "Industry_Label" in data.columns:
        data["Genre_Group"] = data["Industry_Label"]
    if "Music_Genre" not in data.columns:
        data["Music_Genre"] = "Unknown"
    if "Music_Subgenre" not in data.columns:
        data["Music_Subgenre"] = "Unknown"
    for col in NUMERIC_COLUMNS:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")
    return data.dropna(subset=["Days", "T10", "Peak_Rank", "Peak_Count", "PkStreams", "Total"])

def add_longevity_target(data: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    data = data.copy()
    t1 = data["Days"].quantile(1/3)
    t2 = data["Days"].quantile(2/3)
    def classify(days: float) -> str:
        if days < t1:
            return "Jangka Pendek"
        if days < t2:
            return "Jangka Menengah"
        return "Jangka Panjang"
    data["Longevity_Target"] = data["Days"].apply(classify)
    threshold = {"T1": float(t1), "T2": float(t2), "rule_short": "D < T1", "rule_medium": "T1 <= D < T2", "rule_long": "D >= T2"}
    return data, threshold
