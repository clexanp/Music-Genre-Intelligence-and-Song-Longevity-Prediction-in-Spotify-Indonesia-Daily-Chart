from __future__ import annotations

from pathlib import Path
import json

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from preprocessing import add_longevity_target, clean_dataset, load_dataset

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "processed" / "kworb_kpop_indopop_filtered.csv"
MODEL_DIR = ROOT / "models"

FEATURES = [
    "Genre_Group",
    "Industry_Label",
    "Music_Genre",
    "Mood_Class",
    "T10",
    "Peak_Rank",
    "Peak_Count",
    "PkStreams",
    "Total",
]

def main() -> None:
    MODEL_DIR.mkdir(exist_ok=True)

    data = clean_dataset(load_dataset(DATA_PATH))

    data, threshold = add_longevity_target(data)

    features = [col for col in FEATURES if col in data.columns]
    X = data[features]
    y = data["Longevity_Target"]

    categorical_features = [
        col for col in ["Genre_Group", "Industry_Label", "Music_Genre", "Mood_Class"]
        if col in features
    ]
    numeric_features = [col for col in features if col not in categorical_features]

    preprocess = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
        ("num", "passthrough", numeric_features),
    ])

    model = RandomForestClassifier(random_state=42, class_weight="balanced")

    pipe = Pipeline([
        ("preprocess", preprocess),
        ("model", model),
    ])

    params = {
        "model__n_estimators": [100, 200, 300],
        "model__max_depth": [3, 4, 5, None],
        "model__min_samples_split": [2, 5, 10],
    }

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y,
    )

    grid = GridSearchCV(
        pipe,
        params,
        scoring="f1_macro",
        cv=StratifiedKFold(n_splits=3, shuffle=True, random_state=42),
        n_jobs=-1,
    )

    grid.fit(X_train, y_train)

    best_model = grid.best_estimator_
    predictions = best_model.predict(X_test)
    labels = sorted(y.unique())

    joblib.dump(best_model, MODEL_DIR / "longevity_model.pkl")

    pd.DataFrame(
        classification_report(y_test, predictions, output_dict=True, zero_division=0)
    ).transpose().to_csv(MODEL_DIR / "classification_report.csv")

    pd.DataFrame(
        confusion_matrix(y_test, predictions, labels=labels),
        index=[f"Actual {label}" for label in labels],
        columns=[f"Predicted {label}" for label in labels],
    ).to_csv(MODEL_DIR / "confusion_matrix.csv")

    metrics = {
        "accuracy": float(accuracy_score(y_test, predictions)),
        "f1_macro": float(f1_score(y_test, predictions, average="macro")),
        "best_params": grid.best_params_,
        "rows_used": int(len(data)),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "features": features,
        "target": "Longevity_Target",
        "threshold": threshold,
        "classes": labels,
        "classification_report": classification_report(
            y_test, predictions, output_dict=True, zero_division=0
        ),
        "confusion_matrix": confusion_matrix(y_test, predictions, labels=labels).tolist(),
    }

    (MODEL_DIR / "metrics.json").write_text(
        json.dumps(metrics, indent=2),
        encoding="utf-8",
    )

if __name__ == "__main__":
    main()
