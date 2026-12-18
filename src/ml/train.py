import argparse
from pathlib import Path
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from src.config import ARTIFACTS_DIR, DATA_DIR, MODEL_PATH, RAW_DATA_PATH
from src.ml.preprocessing import (
    FEATURE_COLUMNS,
    TARGET_COLUMN,
    build_preprocessor,
    clean_credit_risk_dataframe,
)


def resolve_dataset_path(custom_path: str | None = None) -> Path:
    if custom_path:
        path = Path(custom_path)
        if path.exists():
            return path
        raise FileNotFoundError(f"Nie znaleziono pliku: {path}")

    for candidate in (RAW_DATA_PATH, DATA_DIR / "credit_risk_dataset.csv"):
        if candidate.exists():
            return candidate

    raise FileNotFoundError(
        "Brak zbioru Credit Risk Dataset."
    )


def train_and_save_model(data_path: str | None = None) -> None:
    dataset_path = resolve_dataset_path(data_path)
    print(f"Wczytywanie zbioru danych: {dataset_path}")

    raw_df = pd.read_csv(dataset_path)
    print(f"Rekordy: {len(raw_df):,}")

    df = clean_credit_risk_dataframe(raw_df)
    print(f"Rekordy po czyszczeniu: {len(df):,} (usunięto: {len(raw_df) - len(df):,})")
    print("Rozkład zmiennej docelowej loan_status (0 = spłacony, 1 = niespłacony):")
    print(df[TARGET_COLUMN].value_counts().to_string())

    X = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    pipeline = Pipeline(steps=[
        ("preprocessor", build_preprocessor()),
        ("classifier", RandomForestClassifier(
            n_estimators=250,
            max_depth=18,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,
        )),
    ])

    print("\nTrenowanie modelu")
    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)
    y_proba = pipeline.predict_proba(X_test)[:, 1]

    acc = accuracy_score(y_test, y_pred)
    f1_default = f1_score(y_test, y_pred, pos_label=1)
    roc_auc = roc_auc_score(y_test, y_proba)

    print(f"\nAccuracy:        {acc:.4f}")
    print(f"F1 (Default=1):  {f1_default:.4f}")
    print(f"ROC-AUC:         {roc_auc:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=["Spłacony (0)", "Niespłacony (1)"]))
    print("Confusion Matrix (wiersze: rzeczywiste, kolumny: predykcja [0, 1]):")
    print(confusion_matrix(y_test, y_pred))

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH, compress=3)
    size_mb = MODEL_PATH.stat().st_size / (1024 * 1024)
    print(f"\nModel zapisany w: {MODEL_PATH} ({size_mb:.1f} MB)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Trenowanie modelu.")
    parser.add_argument("--data", type=str, default=None, help="Ścieżka do pliku CSV.")
    args = parser.parse_args()
    train_and_save_model(data_path=args.data)
