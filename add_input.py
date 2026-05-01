"""Append a few new wine sample rows to input_data for testing batch prediction."""

import os
import sqlite3

DB_PATH = os.environ.get("DB_PATH", "wine_batch.db")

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

NEW_ROWS = [
    # likely low quality: high volatile acidity, low alcohol
    (8.1, 1.10, 0.00, 2.2, 0.092, 18.0, 60.0, 0.9985, 3.30, 0.45, 9.0),
    # likely medium quality: middle-of-the-road values
    (7.5, 0.55, 0.30, 2.4, 0.075, 20.0, 55.0, 0.9970, 3.25, 0.65, 10.2),
    # likely high quality: low volatile acidity, high alcohol & sulphates
    (7.2, 0.30, 0.45, 2.1, 0.060, 12.0, 30.0, 0.9940, 3.30, 0.85, 12.0),
]


def main() -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    placeholders = ",".join(["?"] * len(FEATURE_COLUMNS))
    column_list = ", ".join(FEATURE_COLUMNS)
    cur.executemany(
        f"INSERT INTO input_data ({column_list}) VALUES ({placeholders})",
        NEW_ROWS,
    )
    conn.commit()
    cur.execute("SELECT MAX(id) FROM input_data")
    last_id = cur.fetchone()[0]
    conn.close()

    inserted = len(NEW_ROWS)
    first_id = last_id - inserted + 1
    print(f"Added {inserted} new rows to input_data (ids {first_id}..{last_id}).")


if __name__ == "__main__":
    main()
