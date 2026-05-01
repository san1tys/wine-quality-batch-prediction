# Wine Quality Batch Prediction Pipeline

A small end-to-end batch ML pipeline that predicts the quality of red-wine
samples from their physicochemical properties. Input rows are read from a
SQLite database, scored by a trained scikit-learn model, and the predictions
are written back into the same database. A scheduler can re-run the batch
every 10 minutes to process newly added rows automatically.

## Dataset

- File: `WineQT.csv`
- Target column: `quality` (integer score, typically 3–8)
- The `Id` column is **not** used as a model feature.
- Features (11 numeric wine chemistry columns):
  `fixed_acidity`, `volatile_acidity`, `citric_acid`, `residual_sugar`,
  `chlorides`, `free_sulfur_dioxide`, `total_sulfur_dioxide`, `density`,
  `ph`, `sulphates`, `alcohol`.

The original CSV column names contain spaces and a capital `pH`; these are
renamed to snake_case in code so the same names can be used safely as SQLite
column names.

## Project structure

```
practice7-ml/
├── train.py          # Train the model → model.joblib, features.joblib
├── init_db.py        # Create wine_batch.db and seed input_data
├── predict_batch.py  # Score unprocessed rows and write to predictions
├── add_input.py      # Append new wine rows to input_data
├── scheduler.py      # Run predict_batch.py every 10 minutes
├── WineQT.csv        # Source dataset
├── requirements.txt
└── README.md
```

## Installation

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## How to use

### 1. Train the model

```bash
python train.py
```

Trains a `RandomForestClassifier` on `WineQT.csv` and prints accuracy,
macro F1 and a full classification report. Saves:

- `model.joblib`    — fitted classifier
- `features.joblib` — ordered list of feature column names

### 2. Initialize the database

```bash
python init_db.py
```

Creates `wine_batch.db` with two tables (`input_data`, `predictions`) and
seeds `input_data` with the first 8 rows from `WineQT.csv`.

### 3. Run a batch prediction

```bash
python predict_batch.py
```

Loads the model, picks up only `input_data` rows that don't yet have a
prediction, scores them, and writes the results to `predictions`.

### 4. Add new input rows

```bash
python add_input.py
```

Inserts a few new wine samples into `input_data`. Running
`predict_batch.py` again will score only those new rows.

### 5. Run on a 10-minute schedule

```bash
python scheduler.py
```

Runs `predict_batch.py` immediately, then every 10 minutes.

## Inspecting results

```bash
sqlite3 wine_batch.db "SELECT i.id, i.alcohol, i.volatile_acidity, i.sulphates,
                              p.prediction, p.prediction_label, p.prediction_timestamp
                       FROM input_data i
                       JOIN predictions p ON p.input_id = i.id
                       ORDER BY i.id;"
```

## Database schema

### `input_data`

| Column                | Type    | Notes                       |
| --------------------- | ------- | --------------------------- |
| id                    | INTEGER | PRIMARY KEY AUTOINCREMENT   |
| fixed_acidity         | REAL    |                             |
| volatile_acidity      | REAL    |                             |
| citric_acid           | REAL    |                             |
| residual_sugar        | REAL    |                             |
| chlorides             | REAL    |                             |
| free_sulfur_dioxide   | REAL    |                             |
| total_sulfur_dioxide  | REAL    |                             |
| density               | REAL    |                             |
| ph                    | REAL    |                             |
| sulphates             | REAL    |                             |
| alcohol               | REAL    |                             |

### `predictions`

| Column               | Type    | Notes                                                     |
| -------------------- | ------- | --------------------------------------------------------- |
| id                   | INTEGER | PRIMARY KEY AUTOINCREMENT                                 |
| input_id             | INTEGER | FOREIGN KEY → input_data.id                               |
| prediction           | INTEGER | predicted quality score (e.g. 3–8)                        |
| prediction_label     | TEXT    | "Low quality" (≤4), "Medium quality" (5–6), "High quality" (≥7) |
| prediction_timestamp | TEXT    | UTC ISO-8601 timestamp                                    |

## Defense summary

- `train.py` — trains the wine-quality classifier and saves the model
  artifacts.
- `init_db.py` — creates and seeds the SQLite database used by the
  pipeline.
- `predict_batch.py` — performs batch inference: reads only unprocessed
  rows, predicts, and stores results back.
- `scheduler.py` — automates batch prediction by running it every 10
  minutes.
