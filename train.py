"""Train a wine-quality classifier on WineQT.csv and save artifacts.

Outputs:
    model.joblib    — fitted RandomForestClassifier
    features.joblib — ordered list of feature column names
"""

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import train_test_split

CSV_PATH = "WineQT.csv"
MODEL_PATH = "model.joblib"
FEATURES_PATH = "features.joblib"

RENAME_MAP = {
    "fixed acidity": "fixed_acidity",
    "volatile acidity": "volatile_acidity",
    "citric acid": "citric_acid",
    "residual sugar": "residual_sugar",
    "chlorides": "chlorides",
    "free sulfur dioxide": "free_sulfur_dioxide",
    "total sulfur dioxide": "total_sulfur_dioxide",
    "density": "density",
    "pH": "ph",
    "sulphates": "sulphates",
    "alcohol": "alcohol",
}

FEATURES = [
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
TARGET = "quality"


def main() -> None:
    df = pd.read_csv(CSV_PATH)
    print(f"Raw shape: {df.shape}")

    df = df.rename(columns=RENAME_MAP)
    if "Id" in df.columns:
        df = df.drop(columns=["Id"])

    df = df.dropna(subset=FEATURES + [TARGET]).reset_index(drop=True)
    df[FEATURES] = df[FEATURES].astype(float)
    df[TARGET] = df[TARGET].astype(int)
    print(f"Clean shape: {df.shape}")
    print(f"Class distribution:\n{df[TARGET].value_counts().sort_index()}\n")

    X = df[FEATURES]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )

    model = RandomForestClassifier(
        n_estimators=300,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    macro_f1 = f1_score(y_test, y_pred, average="macro")

    print(f"Accuracy : {accuracy:.4f}")
    print(f"Macro F1 : {macro_f1:.4f}\n")
    print("Classification report:")
    print(classification_report(y_test, y_pred, zero_division=0))

    joblib.dump(model, MODEL_PATH)
    joblib.dump(FEATURES, FEATURES_PATH)
    print(f"Saved: {MODEL_PATH}, {FEATURES_PATH}")


if __name__ == "__main__":
    main()
