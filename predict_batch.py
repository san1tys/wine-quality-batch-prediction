"""Predict wine quality for unprocessed input_data rows and write results back."""

import os
import sqlite3
from datetime import datetime, timezone

import joblib
import pandas as pd

DB_PATH = os.environ.get("DB_PATH", "wine_batch.db")
MODEL_PATH = os.environ.get("MODEL_PATH", "model.joblib")
FEATURES_PATH = os.environ.get("FEATURES_PATH", "features.joblib")


def quality_to_label(quality: int) -> str:
    if quality <= 4:
        return "Low quality"
    if quality <= 6:
        return "Medium quality"
    return "High quality"


def run_batch() -> None:
    print(
        f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] "
        "Starting wine quality batch prediction..."
    )

    model = joblib.load(MODEL_PATH)
    features = joblib.load(FEATURES_PATH)

    conn = sqlite3.connect(DB_PATH)
    query = """
        SELECT i.*
        FROM input_data i
        LEFT JOIN predictions p ON p.input_id = i.id
        WHERE p.id IS NULL
    """
    df = pd.read_sql_query(query, conn)

    if df.empty:
        print("No new rows to process.")
        conn.close()
        return

    print(f"Found {len(df)} unprocessed rows.")

    X = df[features]
    preds = model.predict(X).astype(int)
    labels = [quality_to_label(int(p)) for p in preds]
    now = datetime.now(timezone.utc).isoformat()

    rows = [
        (int(df.iloc[i]["id"]), int(preds[i]), labels[i], now)
        for i in range(len(df))
    ]

    cur = conn.cursor()
    cur.executemany(
        """
        INSERT INTO predictions (input_id, prediction, prediction_label, prediction_timestamp)
        VALUES (?, ?, ?, ?)
        """,
        rows,
    )
    conn.commit()
    conn.close()

    print(
        f"\n{'ID':>4} | {'alcohol':>7} | {'volatile_acidity':>16} | "
        f"{'sulphates':>9} | {'predicted_quality':>17} | {'prediction_label'}"
    )
    print("-" * 90)
    for i, row in enumerate(rows):
        record = df.iloc[i]
        print(
            f"{row[0]:>4} | "
            f"{record['alcohol']:>7.2f} | "
            f"{record['volatile_acidity']:>16.3f} | "
            f"{record['sulphates']:>9.2f} | "
            f"{row[1]:>17d} | "
            f"{row[2]}"
        )

    print(f"\nWrote {len(rows)} predictions.")


if __name__ == "__main__":
    run_batch()
