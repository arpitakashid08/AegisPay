import pandas as pd
import numpy as np

DATA_PATH = "data/raw/transactions.csv"

print("\nLoading transaction dataset...")

df = pd.read_csv(DATA_PATH)

print(f"Dataset size: {df.shape}")

print("\nBuilding behavioral profiles...")


user_profiles = (
    df[df["is_fraud"] == 0]
    .groupby("user_id")
    .agg(
        avg_amount=("amount", "mean"),
        std_amount=("amount", "std"),

        avg_transactions_10min=(
            "transactions_last_10min",
            "mean"
        ),

        avg_transactions_24h=(
            "transactions_last_24h",
            "mean"
        ),

        avg_failed_auth=(
            "failed_auth_attempts",
            "mean"
        ),

        avg_merchant_risk=(
            "merchant_risk_score",
            "mean"
        )
    )
    .reset_index()
)

user_profiles["std_amount"] = (
    user_profiles["std_amount"]
    .fillna(1)
    .replace(0, 1)
)

df = df.merge(
    user_profiles,
    on="user_id",
    how="left"
)

df["amount_deviation"] = (
    abs(
        df["amount"]
        - df["avg_amount"]
    )
    / df["std_amount"]
)


df["frequency_deviation"] = (
    abs(
        df["transactions_last_24h"]
        - df["avg_transactions_24h"]
    )
    / (
        df["avg_transactions_24h"] + 1
    )
)

df["auth_deviation"] = (
    abs(
        df["failed_auth_attempts"]
        - df["avg_failed_auth"]
    )
    / (
        df["avg_failed_auth"] + 1
    )
)

df["merchant_deviation"] = (
    abs(
        df["merchant_risk_score"]
        - df["avg_merchant_risk"]
    )
)

df["behavior_score"] = (
    0.45 * np.clip(
        df["amount_deviation"] / 5,
        0,
        1
    )
    +
    0.25 * np.clip(
        df["frequency_deviation"] / 5,
        0,
        1
    )
    +
    0.15 * np.clip(
        df["auth_deviation"] / 5,
        0,
        1
    )
    +
    0.15 * np.clip(
        df["merchant_deviation"],
        0,
        1
    )
)


# Convert to 0-100

df["behavior_score"] = (
    df["behavior_score"] * 100
).round(2)

print("\n==========================================")
print("       AEGISPAY BEHAVIOR ENGINE")
print("==========================================")

print(
    f"\nAverage behavior score: "
    f"{df['behavior_score'].mean():.2f}"
)

print(
    f"Median behavior score: "
    f"{df['behavior_score'].median():.2f}"
)


print("\nBehavior score by transaction type:")

print(
    df.groupby("attack_type")[
        "behavior_score"
    ].mean().round(2)
)


OUTPUT_PATH = "data/processed/behavior_scored_transactions.csv"

df.to_csv(
    OUTPUT_PATH,
    index=False
)

print(
    f"\nBehavior-scored dataset saved to:"
)

print(OUTPUT_PATH)