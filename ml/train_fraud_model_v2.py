import os
import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    roc_auc_score,
    average_precision_score
)
from xgboost import XGBClassifier

DATA_PATH = "data/raw/transactions.csv"

MODEL_DIR = "models/fraud_model_v2"

MODEL_PATH = (
    f"{MODEL_DIR}/xgboost_fraud_model_v2.pkl"
)

print("\nLoading dataset...")

df = pd.read_csv(DATA_PATH)

print(
    f"Dataset size: {df.shape}"
)

print("\nBuilding ML features...")


df["amount_deviation"] = (
    abs(
        df["amount"]
        -
        df["avg_user_transaction"]
    )
    /
    (
        df["user_transaction_std"]
        + 1
    )
)
df["transaction_velocity"] = (
    df["transactions_last_10min"]
    /
    (
        df["transactions_last_24h"]
        + 1
    )
)

df["device_account_age_ratio"] = (
    df["device_age_days"]
    /
    (
        df["account_age_days"]
        + 1
    )
)

df["auth_risk"] = np.minimum(
    df["failed_auth_attempts"] / 5,
    1
)

df["velocity_pressure"] = np.minimum(
    df["transactions_last_10min"] / 10,
    1
)

df["beneficiary_location_risk"] = (
    df["new_beneficiary"]
    *
    df["location_changed"]
)

features = [

    "amount",

    "account_age_days",

    "device_age_days",

    "location_changed",

    "new_beneficiary",

    "transactions_last_10min",

    "transactions_last_24h",

    "failed_auth_attempts",

    "hour",

    "day_of_week",

    "avg_user_transaction",

    "user_transaction_std",

    "merchant_risk_score",

    "amount_deviation",

    "transaction_velocity",

    "device_account_age_ratio",

    "auth_risk",

    "velocity_pressure",

    "beneficiary_location_risk"
]


X = df[features]

y = df["is_fraud"]


X_train, X_test, y_train, y_test = (
    train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )
)


print(
    f"\nTraining samples: "
    f"{len(X_train):,}"
)

print(
    f"Testing samples:  "
    f"{len(X_test):,}"
)

print("\nTraining XGBoost v2...")


model = XGBClassifier(

    n_estimators=300,

    max_depth=6,

    learning_rate=0.05,

    subsample=0.85,

    colsample_bytree=0.85,

    objective="binary:logistic",

    eval_metric="logloss",

    random_state=42,

    n_jobs=-1
)


model.fit(
    X_train,
    y_train
)

probabilities = (
    model
    .predict_proba(X_test)[:, 1]
)

predictions = (
    probabilities >= 0.5
).astype(int)

print("\n==========================================")
print("       AEGISPAY BLUE TEAM — ML V2")
print("==========================================")

print("\nClassification Report:\n")

print(
    classification_report(
        y_test,
        predictions,
        target_names=[
            "Normal",
            "Fraud"
        ]
    )
)


roc_auc = roc_auc_score(
    y_test,
    probabilities
)

pr_auc = average_precision_score(
    y_test,
    probabilities
)


print(
    f"ROC-AUC : {roc_auc:.4f}"
)

print(
    f"PR-AUC  : {pr_auc:.4f}"
)


print("\nConfusion Matrix:")

print(
    confusion_matrix(
        y_test,
        predictions
    )
)

importance = (
    pd.DataFrame({
        "feature": features,
        "importance": model.feature_importances_
    })
    .sort_values(
        "importance",
        ascending=False
    )
)


print("\nTop Features:\n")

print(
    importance
    .head(15)
    .to_string(index=False)
)

os.makedirs(
    MODEL_DIR,
    exist_ok=True
)


joblib.dump(
    {
        "model": model,
        "features": features
    },
    MODEL_PATH
)


print(
    "\nModel saved successfully!"
)

print(
    f"Location: {MODEL_PATH}"
)

print(
    "\nAegisPay ML v2 is ready."
)