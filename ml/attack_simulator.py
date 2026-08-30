import sys
import os
import pandas as pd
import numpy as np
import joblib

from attacks.accounts_takeover import generate_account_takeover
from attacks.synthetic_identity import generate_synthetic_identity
from attacks.ai_scam import generate_ai_scam
from attacks.fake_merchant import generate_fake_merchant
from attacks.agentic_abuse import generate_agentic_abuse
from attacks.coordinated_fraud import generate_coordinated_fraud

PROFILE_PATH = "data/processed/user_profiles.csv"

XGB_PATH = "models/fraud_model/xgboost_fraud_model.pkl"

ANOMALY_PATH = "models/anomaly_model/isolation_forest.pkl"

print("\nLoading AegisPay models...")

xgb_bundle = joblib.load(XGB_PATH)

xgb_model = xgb_bundle["model"]

xgb_features = xgb_bundle["features"]


anomaly_bundle = joblib.load(ANOMALY_PATH)

anomaly_model = anomaly_bundle["model"]

scaler = anomaly_bundle["scaler"]

anomaly_features = anomaly_bundle["features"]

profiles = pd.read_csv(
    PROFILE_PATH
)

print("\n==========================================")
print("          AEGISPAY ATTACK LAB")
print("==========================================")

print("\nSelect attack:\n")

print("1. Account Takeover")
print("2. Synthetic Identity")
print("3. AI Scam")
print("4. Fake Merchant")
print("5. Agentic Abuse")
print("6. Coordinated Fraud")
print("0. Exit")


choice = input(
    "\nEnter choice: "
).strip()

if choice == "1":

    attack = generate_account_takeover()

    attack_name = "ACCOUNT TAKEOVER"


elif choice == "2":

    attack = generate_synthetic_identity()

    attack_name = "SYNTHETIC IDENTITY"


elif choice == "3":

    attack = generate_ai_scam()

    attack_name = "AI SCAM"


elif choice == "4":

    attack = generate_fake_merchant()

    attack_name = "FAKE MERCHANT"


elif choice == "5":

    attack = generate_agentic_abuse()

    attack_name = "AGENTIC ABUSE"


elif choice == "6":

    campaign = generate_coordinated_fraud()

    attack_name = "COORDINATED FRAUD"

    print(
        "\n=========================================="
    )

    print(
        "🔴 GENERATED COORDINATED CAMPAIGN"
    )

    print(
        "==========================================\n"
    )

    print(campaign.to_string(index=False))

    sys.exit(0)


elif choice == "0":

    print("\nExiting AegisPay.")

    sys.exit(0)


else:

    print("\nInvalid choice.")

    sys.exit(1)

victim = profiles.sample(
    n=1
).iloc[0]


attack["user_id"] = victim["user_id"]

attack["avg_user_transaction"] = (
    victim["avg_transaction_amount"]
)

attack["user_transaction_std"] = (
    victim["std_transaction_amount"]
)

defaults = {

    "account_age_days":
        victim["account_age_days"],

    "device_age_days":
        victim["device_age_days"],

    "location_changed":
        0,

    "new_beneficiary":
        0,

    "transactions_last_10min":
        1,

    "transactions_last_24h":
        int(
            victim["avg_transactions_24h"]
        ),

    "failed_auth_attempts":
        0,

    "hour":
        np.random.randint(0, 24),

    "day_of_week":
        np.random.randint(0, 7),

    "merchant_risk_score":
        0.30
}


for key, value in defaults.items():

    if key not in attack:

        attack[key] = value

df = pd.DataFrame(
    [attack]
)

for feature in xgb_features:

    if feature not in df.columns:

        df[feature] = 0


X_xgb = df[
    xgb_features
]

fraud_probability = (
    xgb_model
    .predict_proba(X_xgb)[0][1]
)

xgb_score = (
    fraud_probability * 100
)

for feature in anomaly_features:

    if feature not in df.columns:

        df[feature] = 0


X_anomaly = df[
    anomaly_features
]


X_scaled = scaler.transform(
    X_anomaly
)


raw_anomaly = (
    anomaly_model
    .decision_function(
        X_scaled
    )[0]
)


anomaly_score = (
    1 -
    (
        (raw_anomaly + 0.5)
        / 1.0
    )
)

anomaly_score = np.clip(
    anomaly_score * 100,
    0,
    100
)

amount_deviation = (
    abs(
        attack["amount"]
        -
        victim[
            "avg_transaction_amount"
        ]
    )
    /
    (
        victim[
            "std_transaction_amount"
        ]
        + 1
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


amount_signal = min(
    amount_deviation / 10,
    1
)

frequency_signal = min(
    frequency_deviation / 5,
    1
)

auth_signal = min(
    attack[
        "failed_auth_attempts"
    ] / 5,
    1
)

merchant_signal = np.clip(
    attack[
        "merchant_risk_score"
    ],
    0,
    1
)


behavior_score = (

    0.50 * amount_signal

    +

    0.25 * frequency_signal

    +

    0.15 * auth_signal

    +

    0.10 * merchant_signal

) * 100

if attack.get(
    "location_changed",
    0
):

    behavior_score += 5


if attack.get(
    "new_beneficiary",
    0
):

    behavior_score += 5


if attack.get(
    "device_age_days",
    100
) < 30:

    behavior_score += 5


behavior_score = np.clip(
    behavior_score,
    0,
    100
)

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

print("\n==========================================")

print(
    f"🔴 RED TEAM: {attack_name}"
)

print(
    "==========================================\n"
)

for key, value in attack.items():

    print(
        f"{key}: {value}"
    )


print("\n==========================================")

print("🔵 AEGISPAY BLUE TEAM")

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
    "\n=========================================="
)