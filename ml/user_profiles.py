import os
import pandas as pd
import numpy as np

DATA_PATH = "data/raw/transactions.csv"

OUTPUT_DIR = "data/processed"
OUTPUT_PATH = os.path.join(
    OUTPUT_DIR,
    "user_profiles.csv"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)

print("\nLoading transaction dataset...")

df = pd.read_csv(DATA_PATH)

print(f"Dataset size: {df.shape}")


normal_df = df[
    df["is_fraud"] == 0
].copy()

print(
    f"Legitimate transactions: "
    f"{len(normal_df):,}"
)

print("\nBuilding user behavioral profiles...")


profiles = (
    normal_df
    .groupby("user_id")
    .agg(
        avg_transaction_amount=(
            "amount",
            "mean"
        ),

        median_transaction_amount=(
            "amount",
            "median"
        ),

        std_transaction_amount=(
            "amount",
            "std"
        ),

        max_transaction_amount=(
            "amount",
            "max"
        ),
        avg_transactions_10min=(
            "transactions_last_10min",
            "mean"
        ),

        avg_transactions_24h=(
            "transactions_last_24h",
            "mean"
        ),

        max_transactions_24h=(
            "transactions_last_24h",
            "max"
        ),
        avg_failed_auth_attempts=(
            "failed_auth_attempts",
            "mean"
        ),
        avg_merchant_risk=(
            "merchant_risk_score",
            "mean"
        ),
        account_age_days=(
            "account_age_days",
            "median"
        ),

        device_age_days=(
            "device_age_days",
            "median"
        ),
        location_changes=(
            "location_changed",
            "sum"
        ),
        new_beneficiary_count=(
            "new_beneficiary",
            "sum"
        ),
        legitimate_transaction_count=(
            "transaction_id",
            "count"
        )
    )
    .reset_index()
)

profiles["std_transaction_amount"] = (
    profiles["std_transaction_amount"]
    .fillna(
        profiles["avg_transaction_amount"] * 0.5
    )
)

profiles["std_transaction_amount"] = (
    profiles["std_transaction_amount"]
    .replace(0, 1)
)

profiles["normal_amount_upper"] = (
    profiles["avg_transaction_amount"]
    +
    3 * profiles["std_transaction_amount"]
)

profiles["normal_frequency_upper"] = (
    profiles["avg_transactions_24h"]
    +
    3 * (
        profiles["avg_transactions_24h"]
        + 1
    )
)

profiles["profile_id"] = (
    "PROFILE_"
    +
    profiles.index.astype(str).str.zfill(5)
)

profiles.to_csv(
    OUTPUT_PATH,
    index=False
)

print("\n==========================================")
print("       AEGISPAY USER PROFILES")
print("==========================================")

print(
    f"\nProfiles created: "
    f"{len(profiles):,}"
)

print(
    f"Average legitimate transaction: "
    f"₹{profiles['avg_transaction_amount'].mean():,.2f}"
)

print(
    f"Average transaction standard deviation: "
    f"₹{profiles['std_transaction_amount'].mean():,.2f}"
)

print(
    f"\nSaved to:"
)

print(OUTPUT_PATH)
print("\nSample user profiles:\n")

print(
    profiles[
        [
            "profile_id",
            "user_id",
            "avg_transaction_amount",
            "std_transaction_amount",
            "avg_transactions_24h",
            "device_age_days",
            "legitimate_transaction_count"
        ]
    ]
    .head(10)
    .to_string(index=False)
)