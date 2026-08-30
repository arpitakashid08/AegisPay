import os
import joblib
import pandas as pd

from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler




DATA_PATH = "data/raw/transactions.csv"

MODEL_DIR = "models/anomaly_model"
MODEL_PATH = os.path.join(
    MODEL_DIR,
    "isolation_forest.pkl"
)

os.makedirs(MODEL_DIR, exist_ok=True)



print("\nLoading transaction dataset...")

df = pd.read_csv(DATA_PATH)

print(f"Dataset size: {df.shape}")



FEATURES = [
    "amount",
    "account_age_days",
    "device_age_days",
    "transactions_last_10min",
    "transactions_last_24h",
    "failed_auth_attempts",
    "avg_user_transaction",
    "user_transaction_std",
    "merchant_risk_score"
]




normal_df = df[
    df["is_fraud"] == 0
].copy()

X = normal_df[FEATURES]




scaler = StandardScaler()

X_scaled = scaler.fit_transform(X)




print("\nTraining Isolation Forest...")

model = IsolationForest(
    n_estimators=300,
    contamination=0.05,
    random_state=42,
    n_jobs=-1
)

model.fit(X_scaled)




joblib.dump(
    {
        "model": model,
        "scaler": scaler,
        "features": FEATURES
    },
    MODEL_PATH
)


all_X = df[FEATURES]

all_X_scaled = scaler.transform(all_X)

predictions = model.predict(all_X_scaled)


df["anomaly_prediction"] = predictions

df["is_anomaly"] = (
    df["anomaly_prediction"] == -1
).astype(int)



print("\n==========================================")
print("       AEGISPAY ANOMALY DETECTOR")
print("==========================================")

print(
    f"\nTotal transactions: {len(df):,}"
)

print(
    f"Anomalies detected: "
    f"{df['is_anomaly'].sum():,}"
)

print(
    f"Anomaly rate: "
    f"{df['is_anomaly'].mean() * 100:.2f}%"
)


print("\nAnomalies by actual transaction type:")

print(
    pd.crosstab(
        df["attack_type"],
        df["is_anomaly"]
    )
)


print("\nModel saved successfully!")

print(
    f"Location: {MODEL_PATH}"
)