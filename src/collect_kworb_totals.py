from __future__ import annotations

import re
from pathlib import Path
import pandas as pd
from genre_labeling import label_genre
from mood_labeling import enrich_mood

URL = "https://kworb.net/spotify/country/id_daily_totals.html"
RAW_OUT = Path("data/raw/kworb_spotify_indonesia_daily_totals_top1000.csv")
FILTERED_OUT = Path("data/processed/kworb_kpop_indopop_filtered.csv")
MOOD_REF_PATH = Path("data/reference/audio_mood_reference.csv")

def clean_int(value):
    if pd.isna(value):
        return None
    text = str(value).replace(",", "").replace("+", "").strip()
    text = re.sub(r"[^0-9\-]", "", text)
    if text in ["", "-"]:
        return None
    return int(text)

def parse_peak(value):
    """Parse examples: '1(x20)', '3(x14)', '6', '11'."""
    text = str(value).strip()
    m_rank = re.search(r"(\d+)", text)
    m_count = re.search(r"x(\d+)", text)
    peak_rank = int(m_rank.group(1)) if m_rank else None
    peak_count = int(m_count.group(1)) if m_count else 0
    return peak_rank, peak_count

def split_artist_title(text: str):
    text = str(text).strip()
    if " - " in text:
        artist, title = text.split(" - ", 1)
        return artist.strip(), title.strip()
    return text, ""

def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [" ".join([str(x) for x in col if str(x) != "nan"]).strip() for col in df.columns]
    else:
        df.columns = [str(c).strip() for c in df.columns]

    df = df.loc[:, ~df.columns.str.contains("^Unnamed", case=False, regex=True)]

    artist_col = None
    for c in df.columns:
        if "Artist" in c and "Title" in c:
            artist_col = c
            break
    if artist_col is None:
        artist_col = df.columns[0]

    rename = {}
    for c in df.columns:
        lc = c.lower().replace(" ", "")
        if c == artist_col:
            rename[c] = "Artist_and_Title"
        elif lc == "days":
            rename[c] = "Days"
        elif lc == "t10":
            rename[c] = "T10"
        elif lc.startswith("pk"):
            rename[c] = "Pk_Raw"
        elif "pkstreams" in lc:
            rename[c] = "PkStreams"
        elif lc == "total":
            rename[c] = "Total"
    df = df.rename(columns=rename)
    return df

def scrape_kworb_totals(limit: int = 1000) -> pd.DataFrame:
    tables = pd.read_html(URL)
    if not tables:
        raise RuntimeError("Tidak ada tabel yang ditemukan dari Kworb.")
    df = standardize_columns(tables[0]).copy()
    df = df.head(limit).copy()

    if "Artist_and_Title" not in df.columns:
        raise ValueError(f"Kolom Artist_and_Title tidak ditemukan. Kolom tersedia: {df.columns.tolist()}")

    df[["Artist", "Title"]] = df["Artist_and_Title"].apply(lambda x: pd.Series(split_artist_title(x)))

    for col in ["Days", "T10", "PkStreams", "Total"]:
        if col in df.columns:
            df[col] = df[col].apply(clean_int)
        else:
            df[col] = None

    if "Pk_Raw" not in df.columns:
        if "Pk" in df.columns:
            df = df.rename(columns={"Pk": "Pk_Raw"})
        else:
            df["Pk_Raw"] = ""
    parsed = df["Pk_Raw"].apply(parse_peak)
    df["Peak_Rank"] = parsed.apply(lambda x: x[0])
    df["Peak_Count"] = parsed.apply(lambda x: x[1])

    df.insert(0, "Source", "Kworb Spotify Daily Chart Totals - Indonesia")
    df.insert(1, "Coverage_Start", "2016-03-30")
    df.insert(2, "Coverage_End", "2026-05-20")
    df.insert(3, "Dataset_Rank", range(1, len(df) + 1))
    df["Genre_Group"] = df["Artist"].apply(label_genre)
    df = enrich_mood(df, reference_path=MOOD_REF_PATH)

    keep = ["Source", "Coverage_Start", "Coverage_End", "Dataset_Rank", "Artist", "Title", "Days", "T10", "Pk_Raw", "Peak_Rank", "Peak_Count", "PkStreams", "Total", "Genre_Group", "Mood_Class", "Mood_Source", "Mood_Calm", "Mood_Energetic", "Mood_Happy", "Mood_Sad"]
    return df[keep]

def make_longevity_class(data: pd.DataFrame) -> pd.Series:
    """Create balanced longevity target from Days using quantile-based bins.

    The labels are relative to the selected final dataset:
    - lowest third  = Jangka Pendek
    - middle third  = Jangka Menengah
    - highest third = Jangka Panjang
    """
    return pd.qcut(
        data["Days"].rank(method="first"),
        q=3,
        labels=["Jangka Pendek", "Jangka Menengah", "Jangka Panjang"],
    )

def build_balanced_reference_dataset(df: pd.DataFrame, per_genre: int = 25) -> pd.DataFrame:
    """Keep only Indonesian Pop and KPOP songs that are matched to audio_mood_reference.

    This avoids fallback mood guessing and makes the final dataset balanced:
    25 Indonesian Pop + 25 KPOP = 50 songs.
    """
    filtered = df[
        df["Genre_Group"].isin(["Indonesian Pop", "KPOP"])
        & (df["Mood_Source"] == "audio_mood_reference")
    ].copy()

    selected_parts = []
    for genre in ["Indonesian Pop", "KPOP"]:
        part = (
            filtered[filtered["Genre_Group"] == genre]
            .sort_values(["Total", "Days"], ascending=False)
            .head(per_genre)
            .copy()
        )
        if len(part) < per_genre:
            raise ValueError(
                f"Data {genre} yang match audio_mood_reference hanya {len(part)} lagu. "
                f"Butuh minimal {per_genre} lagu."
            )
        selected_parts.append(part)

    final = pd.concat(selected_parts, ignore_index=True)
    final["Longevity_Class"] = make_longevity_class(final)
    return final.reset_index(drop=True)

def main():
    RAW_OUT.parent.mkdir(parents=True, exist_ok=True)
    FILTERED_OUT.parent.mkdir(parents=True, exist_ok=True)
    df = scrape_kworb_totals(limit=1000)
    df.to_csv(RAW_OUT, index=False, encoding="utf-8-sig")

    final = build_balanced_reference_dataset(df, per_genre=25)
    final.to_csv(FILTERED_OUT, index=False, encoding="utf-8-sig")

    audit_path = FILTERED_OUT.parent / "mood_reference_audit_25_25.csv"
    final[["Artist", "Title", "Genre_Group", "Mood_Class", "Mood_Source", "Days", "T10", "PkStreams", "Total", "Longevity_Class"]].to_csv(
        audit_path, index=False, encoding="utf-8-sig"
    )

    print(f"Raw saved: {RAW_OUT} ({len(df)} rows)")
    print(f"Balanced filtered saved: {FILTERED_OUT} ({len(final)} rows)")
    print(final["Genre_Group"].value_counts())
    print(final["Mood_Source"].value_counts())

if __name__ == "__main__":
    main()
