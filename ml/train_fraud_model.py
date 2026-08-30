import os
import joblib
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
MODEL_DIR = "models/fraud_model"
MODEL_PATH = os.path.join(MODEL_DIR, "xgboost_fraud_model.pkl")

os.makedirs(MODEL_DIR, exist_ok=True)
print("\nLoading dataset...")

df = pd.read_csv(DATA_PATH)

print(f"Dataset size: {df.shape}")

FEATURES = [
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
    "merchant_risk_score"
]

TARGET = "is_fraud"


X = df[FEATURES]
y = df[TARGET]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print(f"\nTraining samples: {len(X_train):,}")
print(f"Testing samples:  {len(X_test):,}")

print("\nTraining XGBoost model...")

model = XGBClassifier(
    n_estimators=300,
    max_depth=6,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8,
    objective="binary:logistic",
    eval_metric="logloss",
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

y_probability = model.predict_proba(X_test)[:, 1]

y_prediction = (
    y_probability >= 0.50
).astype(int)

print("\n==========================================")
print("          AEGISPAY BLUE TEAM")
print("==========================================")

print("\nClassification Report:\n")

print(
    classification_report(
        y_test,
        y_prediction,
        target_names=["Normal", "Fraud"]
    )
)

roc_auc = roc_auc_score(
    y_test,
    y_probability
)

pr_auc = average_precision_score(
    y_test,
    y_probability
)

print(f"ROC-AUC : {roc_auc:.4f}")
print(f"PR-AUC  : {pr_auc:.4f}")


matrix = confusion_matrix(
    y_test,
    y_prediction
)

print("\nConfusion Matrix:")
print(matrix)

joblib.dump(
    {
        "model": model,
        "features": FEATURES
    },
    MODEL_PATH
)

print("\nModel saved successfully!")

print(
    f"Location: {MODEL_PATH}"
)

print("\nBlue Team model is ready.")