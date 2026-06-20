from __future__ import annotations

import re
from pathlib import Path
import pandas as pd

MOOD_MAP = {
    "Sad": "Galau/Sedih",
    "Happy": "Senang",
    "Energetic": "Energik",
    "Calm": "Tenang/Calm",
}
MOOD_ORDER = ["Galau/Sedih", "Senang", "Energik", "Tenang/Calm"]
SCORE_COLUMNS = ["Calm", "Energetic", "Happy", "Sad"]

def _normalize_text(value: str) -> str:
    text = str(value).lower().strip()
    text = text.replace("’", "'")
    text = re.sub(r"\([^)]*\)", " ", text)
    text = re.sub(r"feat\..*|ft\..*|featuring.*|with.*", " ", text)
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def _mood_from_scores(row: pd.Series) -> str:
    available = {col: row.get(col, 0) for col in SCORE_COLUMNS if pd.notna(row.get(col, None))}
    if not available:
        return "Unknown"
    english_mood = max(available, key=available.get)
    return MOOD_MAP.get(english_mood, english_mood)

def _heuristic_mood(title: str, artist: str = "") -> str:
    """Fallback mood when a track is not found in the audio mood reference dataset.

    This is intentionally simple and transparent for bootcamp-level presentation.
    It uses title keywords and well-known song context, not a hidden AI model.
    """
    text = f"{artist} {title}".lower()

    sad_keywords = [
        "serana", "runtuh", "duka", "tak segampang", "penjaga hati", "selamat",
        "seandainya", "sempurna", "nanti kita", "kembali pulang", "hati-hati",
        "bertau", "monolog", "pesan terakhir", "don’t say", "don't say", "sweet night", "ditto",
    ]
    happy_keywords = [
        "dynamite", "permission to dance", "boy with luv", "hype boy", "attention",
        "after like", "the feels", "left and right", "rapsodi", "bbibbi", "omg",
    ]
    energetic_keywords = [
        "how you like that", "solo", "love dive", "pink venom", "shut down", "next level",
        "hot", "mic drop", "i can't stop me", "igloo", "up - karina", "feel my rhythm",
    ]
    calm_keywords = [
        "rumah ke rumah", "monokrom", "komang", "evaluasi", "life goes on", "fly to my room",
        "moonlit floor", "nina",
    ]

    if any(k in text for k in sad_keywords):
        return "Galau/Sedih"
    if any(k in text for k in energetic_keywords):
        return "Energik"
    if any(k in text for k in happy_keywords):
        return "Senang"
    if any(k in text for k in calm_keywords):
        return "Tenang/Calm"
    return "Unknown"

def _scores_for_heuristic(mood: str) -> dict[str, float]:
    base = {"Calm": 0.05, "Energetic": 0.05, "Happy": 0.05, "Sad": 0.05}
    if mood == "Galau/Sedih":
        base.update({"Sad": 0.80, "Calm": 0.10})
    elif mood == "Senang":
        base.update({"Happy": 0.80, "Energetic": 0.10})
    elif mood == "Energik":
        base.update({"Energetic": 0.80, "Happy": 0.10})
    elif mood == "Tenang/Calm":
        base.update({"Calm": 0.80, "Sad": 0.10})
    else:
        base.update({"Calm": 0.25, "Energetic": 0.25, "Happy": 0.25, "Sad": 0.25})
    return base

def load_mood_reference(path: str | Path = "data/reference/audio_mood_reference.csv") -> pd.DataFrame | None:
    path = Path(path)
    if not path.exists():
        return None
    ref = pd.read_csv(path)
    required = {"track", "artist"}
    if not required.issubset(set(ref.columns)):
        return None
    ref = ref.copy()
    ref["_track_norm"] = ref["track"].apply(_normalize_text)
    ref["_artist_norm"] = ref["artist"].apply(_normalize_text)
    for col in SCORE_COLUMNS:
        if col not in ref.columns:
            ref[col] = 0.0
        ref[col] = pd.to_numeric(ref[col], errors="coerce").fillna(0.0)
    ref["Mood_Class"] = ref.apply(_mood_from_scores, axis=1)
    ref["_score_max"] = ref[SCORE_COLUMNS].max(axis=1)
    ref = ref.sort_values("_score_max", ascending=False).drop_duplicates(["_track_norm", "_artist_norm"])
    ref = ref.drop_duplicates(["_track_norm"])
    return ref

def enrich_mood(df: pd.DataFrame, reference_path: str | Path = "data/reference/audio_mood_reference.csv") -> pd.DataFrame:
    """Add Mood_Class and mood score columns to Kworb dataset.

    Matching priority:
    1. exact normalized artist + title match from audio mood reference
    2. exact normalized title match from audio mood reference
    3. transparent keyword/manual fallback
    """
    out = df.copy()
    ref = load_mood_reference(reference_path)

    mood_values = []
    mood_sources = []
    score_rows = []

    if ref is not None:
        ref_pair = {f"{r['_artist_norm']}|{r['_track_norm']}": r for r in ref.to_dict("records")}
        ref_title = {r["_track_norm"]: r for r in ref.to_dict("records")}
    else:
        ref_pair, ref_title = {}, {}

    for row in out.itertuples(index=False):
        artist = getattr(row, "Artist", "")
        title = getattr(row, "Title", "")
        artist_norm = _normalize_text(artist)
        title_norm = _normalize_text(title)
        key = f"{artist_norm}|{title_norm}"

        ref_row = ref_pair.get(key) or ref_title.get(title_norm)
        if ref_row is not None:
            mood = ref_row["Mood_Class"]
            scores = {col: float(ref_row[col]) for col in SCORE_COLUMNS}
            source = "audio_mood_reference"
        else:
            mood = _heuristic_mood(title=title, artist=artist)
            scores = _scores_for_heuristic(mood)
            source = "keyword_fallback"

        mood_values.append(mood)
        mood_sources.append(source)
        score_rows.append(scores)

    out["Mood_Class"] = mood_values
    out["Mood_Source"] = mood_sources
    for col in SCORE_COLUMNS:
        out[f"Mood_{col}"] = [scores[col] for scores in score_rows]

    return out
