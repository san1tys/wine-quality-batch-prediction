"""Create wine_batch.db with input_data + predictions tables and seed sample rows."""

import os
import sqlite3

import pandas as pd

DB_PATH = os.environ.get("DB_PATH", "wine_batch.db")
CSV_PATH = "WineQT.csv"
SEED_ROWS = 8

RENAME_MAP = {
    "fixed acidity": "fixed_acidity",
    "volatile acidity": "volatile_acidity",
    "citric acid": "citric_acid",
    "residual sugar": "residual_sugar",
    "free sulfur dioxide": "free_sulfur_dioxide",
    "total sulfur dioxide": "total_sulfur_dioxide",
    "pH": "ph",
}

FEATURE_COLUMNS = [
    "fixed_acidity",
    "volatile_acidity",
    "citric_acid",
    "residual_sugar",
    "chlorides",
    "free_sulfur_dioxide",
    "total_sulfur_dioxide",
    "density",
    "ph",
    "sulphates",
    "alcohol",
]


def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("DROP TABLE IF EXISTS predictions")
    cur.execute("DROP TABLE IF EXISTS input_data")

    cur.execute(
        """
        CREATE TABLE input_data (
            id                   INTEGER PRIMARY KEY AUTOINCREMENT,
            fixed_acidity        REAL,
            volatile_acidity     REAL,
            citric_acid          REAL,
            residual_sugar       REAL,
            chlorides            REAL,
            free_sulfur_dioxide  REAL,
            total_sulfur_dioxide REAL,
            density              REAL,
            ph                   REAL,
            sulphates            REAL,
            alcohol              REAL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE predictions (
            id                   INTEGER PRIMARY KEY AUTOINCREMENT,
            input_id             INTEGER,
            prediction           INTEGER,
            prediction_label     TEXT,
            prediction_timestamp TEXT,
            FOREIGN KEY(input_id) REFERENCES input_data(id)
        )
        """
    )

    df = pd.read_csv(CSV_PATH).rename(columns=RENAME_MAP)
    seed_df = df[FEATURE_COLUMNS].head(SEED_ROWS)

    placeholders = ",".join(["?"] * len(FEATURE_COLUMNS))
    column_list = ", ".join(FEATURE_COLUMNS)
    cur.executemany(
        f"INSERT INTO input_data ({column_list}) VALUES ({placeholders})",
        seed_df.itertuples(index=False, name=None),
    )

    conn.commit()

    cur.execute("SELECT COUNT(*) FROM input_data")
    input_count = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM predictions")
    pred_count = cur.fetchone()[0]
    conn.close()

    print(f"Database initialized: {DB_PATH}")
    print(f"  input_data rows : {input_count}")
    print(f"  predictions rows: {pred_count}")


if __name__ == "__main__":
    init_db()
