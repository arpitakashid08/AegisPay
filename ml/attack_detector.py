import joblib
import random
import time
import pandas as pd
import numpy as np

from attacks.accounts_takeover import generate_account_takeover

PROFILE_PATH = (
    "data/processed/user_profiles.csv"
)

XGB_MODEL_PATH = (
    "models/fraud_model/xgboost_fraud_model.pkl"
)

ANOMALY_MODEL_PATH = (
    "models/anomaly_model/isolation_forest.pkl"
)

print("\nLoading user profiles...")

profiles = pd.read_csv(
    PROFILE_PATH
)

print(
    f"Loaded {len(profiles):,} user profiles."
)
victim = profiles.sample(
    n=1,
    random_state=random.randint(0, 10000)
).iloc[0]


print("\n==========================================")
print("          TARGET USER")
print("==========================================")

print(
    f"\nUser ID: "
    f"{victim['user_id']}"
)

print(
    f"Account age: "
    f"{victim['account_age_days']:.0f} days"
)

print(
    f"Average transaction: "
    f"₹{victim['avg_transaction_amount']:,.2f}"
)

print(
    f"Transaction deviation: "
    f"₹{victim['std_transaction_amount']:,.2f}"
)

print(
    f"Average 24h transactions: "
    f"{victim['avg_transactions_24h']:.2f}"
)

print(
    f"Device age: "
    f"{victim['device_age_days']:.0f} days"
)


print("\nGenerating attack...")

attack = generate_account_takeover()

attack["user_id"] = victim["user_id"]


print("\n==========================================")
print("        🔴 RED TEAM ATTACK")
print("==========================================")

for key, value in attack.items():

    print(
        f"{key}: {value}"
    )

print("\nLoading AegisPay models...")

xgb_bundle = joblib.load(
    XGB_MODEL_PATH
)

xgb_model = xgb_bundle["model"]

xgb_features = xgb_bundle["features"]


anomaly_bundle = joblib.load(
    ANOMALY_MODEL_PATH
)

anomaly_model = anomaly_bundle["model"]

scaler = anomaly_bundle["scaler"]

anomaly_features = anomaly_bundle["features"]


df = pd.DataFrame(
    [attack]
)

df["avg_user_transaction"] = (
    victim["avg_transaction_amount"]
)

df["user_transaction_std"] = (
    victim["std_transaction_amount"]
)

df["hour"] = attack.get(
    "hour",
    22
)

df["day_of_week"] = attack.get(
    "day_of_week",
    3
)

print("\nRunning XGBoost...")

start_time = time.perf_counter()

X_xgb = df[xgb_features]

fraud_probability = (
    xgb_model
    .predict_proba(X_xgb)[0][1]
)

xgb_score = (
    fraud_probability * 100
)

print("Running Isolation Forest...")

X_anomaly = df[anomaly_features]

X_scaled = scaler.transform(
    X_anomaly
)

raw_anomaly = (
    anomaly_model
    .decision_function(X_scaled)[0]
)

anomaly_score = (
    1
    -
    (
        (
            raw_anomaly + 0.5
        )
        / 1.0
    )
)

anomaly_score = np.clip(
    anomaly_score * 100,
    0,
    100
)


print("Running Behavior Engine...")

amount_deviation = (
    abs(
        attack["amount"]
        -
        victim["avg_transaction_amount"]
    )
    /
    (
        victim["std_transaction_amount"]
        +
        1
    )
)

frequency_deviation = (
    abs(
        attack[
            "transactions_last_24h"
        ]
        -
        victim[
            "avg_transactions_24h"
        ]
    )
    /
    (
        victim[
            "avg_transactions_24h"
        ]
        + 1
    )
)


auth_deviation = (
    attack[
        "failed_auth_attempts"
    ]
)
merchant_deviation = (
    attack[
        "merchant_risk_score"
    ]
    -
    victim[
        "avg_merchant_risk"
    ]
)

amount_signal = min(
    amount_deviation / 10,
    1
)

frequency_signal = min(
    frequency_deviation / 5,
    1
)

auth_signal = min(
    auth_deviation / 5,
    1
)

merchant_signal = np.clip(
    merchant_deviation,
    0,
    1
)


# ==========================================
# BEHAVIOR SCORE
# ==========================================

behavior_score = (
    0.45 * amount_signal
    +
    0.25 * frequency_signal
    +
    0.15 * auth_signal
    +
    0.15 * merchant_signal
)

behavior_score *= 100

security_bonus = 0


if attack["location_changed"] == 1:

    security_bonus += 5


if attack["new_beneficiary"] == 1:

    security_bonus += 5


if (
    attack["device_age_days"]
    <
    30
):

    security_bonus += 5


behavior_score = min(
    behavior_score + security_bonus,
    100
)

print("Running Risk Engine...")

risk_score = (
    0.50 * xgb_score
    +
    0.25 * anomaly_score
    +
    0.25 * behavior_score
)

risk_score = np.clip(
    risk_score,
    0,
    100
)


if risk_score >= 75:

    decision = "BLOCK"

elif risk_score >= 45:

    decision = "REVIEW"

else:

    decision = "ALLOW"


latency = (
    time.perf_counter()
    - start_time
)

latency_ms = latency * 1000

reasons = []


if xgb_score >= 75:

    reasons.append(
        "High probability of known fraud pattern"
    )


if anomaly_score >= 60:

    reasons.append(
        "Transaction is highly anomalous"
    )


if amount_deviation >= 3:

    reasons.append(
        "Transaction amount is far above user's normal behavior"
    )


if attack["location_changed"]:

    reasons.append(
        "Unusual location change detected"
    )


if attack["new_beneficiary"]:

    reasons.append(
        "New beneficiary detected"
    )


if attack["device_age_days"] < 30:

    reasons.append(
        "Recently registered device detected"
    )


if attack["failed_auth_attempts"] >= 3:

    reasons.append(
        "Multiple failed authentication attempts"
    )

print("\n==========================================")
print("          🔵 AEGISPAY DEFENSE")
print("==========================================")

print(
    f"\nXGBoost Fraud Score : "
    f"{xgb_score:.2f}/100"
)

print(
    f"Anomaly Score       : "
    f"{anomaly_score:.2f}/100"
)

print(
    f"Behavior Score      : "
    f"{behavior_score:.2f}/100"
)

print(
    f"\n🔥 FINAL RISK SCORE : "
    f"{risk_score:.2f}/100"
)

print(
    f"\n🚨 DECISION          : "
    f"{decision}"
)

print(
    f"\n⚡ Detection latency : "
    f"{latency_ms:.2f} ms"
)


print("\nWhy AegisPay flagged this:")

for reason in reasons:

    print(
        f"  • {reason}"
    )

print(
    "\n=========================================="
)