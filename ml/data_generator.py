import os
import random
import numpy as np
import pandas as pd
from faker import Faker

fake = Faker()

NUM_TRANSACTIONS = 100000
FRAUD_RATIO = 0.10

OUTPUT_DIR = "data/raw"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "transactions.csv")

os.makedirs(OUTPUT_DIR, exist_ok=True)

random.seed(42)
np.random.seed(42)

MERCHANT_CATEGORIES = [
    "grocery",
    "electronics",
    "fashion",
    "travel",
    "food",
    "utilities",
    "healthcare",
    "entertainment"
]

LOCATIONS = [
    "Mumbai",
    "Delhi",
    "Bangalore",
    "Pune",
    "Hyderabad",
    "Chennai",
    "Kolkata",
    "Ahmedabad"
]

ATTACK_TYPES = [
    "account_takeover",
    "synthetic_identity",
    "ai_scam",
    "fake_merchant",
    "agentic_abuse",
    "coordinated_fraud"
]

NUM_USERS = 10000

users = []

for i in range(NUM_USERS):
    users.append({
        "user_id": f"USR_{i:05d}",
        "account_age_days": random.randint(30, 2500),
        "device_age_days": random.randint(10, 1000),
        "home_location": random.choice(LOCATIONS),
        "avg_transaction": round(random.uniform(500, 10000), 2),
        "transaction_std": round(random.uniform(200, 4000), 2),
        "normal_daily_transactions": random.randint(1, 10),
    })

users_df = pd.DataFrame(users)

transactions = []

num_fraud = int(NUM_TRANSACTIONS * FRAUD_RATIO)
num_normal = NUM_TRANSACTIONS - num_fraud
attack_distribution = (
    ["account_takeover"] * 1800
    + ["synthetic_identity"] * 1600
    + ["ai_scam"] * 1700
    + ["fake_merchant"] * 1400
    + ["agentic_abuse"] * 1700
    + ["coordinated_fraud"] * 1800
)

random.shuffle(attack_distribution)

for i in range(num_normal):

    user = users[random.randrange(NUM_USERS)]

    amount = max(
        50,
        np.random.normal(
            user["avg_transaction"],
            user["transaction_std"]
        )
    )

    location_changed = random.random() < 0.04
    new_beneficiary = random.random() < 0.08

    transactions.append({
        "transaction_id": f"TX_{i:06d}",
        "user_id": user["user_id"],
        "merchant_id": f"MER_{random.randint(1, 3000):04d}",

        "amount": round(amount, 2),

        "merchant_category": random.choice(MERCHANT_CATEGORIES),

        "account_age_days": user["account_age_days"],
        "device_age_days": user["device_age_days"],

        "location": user["home_location"],
        "location_changed": int(location_changed),

        "new_beneficiary": int(new_beneficiary),

        "transactions_last_10min": random.randint(0, 3),
        "transactions_last_24h": random.randint(1, 15),

        "failed_auth_attempts": random.choices(
            [0, 1, 2, 3],
            weights=[85, 10, 4, 1]
        )[0],

        "hour": random.randint(6, 23),
        "day_of_week": random.randint(0, 6),

        "avg_user_transaction": round(user["avg_transaction"], 2),
        "user_transaction_std": round(user["transaction_std"], 2),

        "merchant_risk_score": round(
            random.uniform(0.05, 0.40), 3
        ),

        "is_fraud": 0,
        "attack_type": "normal"
    })

for i in range(num_fraud):

    user = users[random.randrange(NUM_USERS)]

    attack_type = attack_distribution[i]

    amount = max(
        100,
        np.random.normal(
            user["avg_transaction"],
            user["transaction_std"] * 1.5
        )
    )

    device_age = user["device_age_days"]
    account_age = user["account_age_days"]

    location_changed = 0
    new_beneficiary = 0

    transactions_10min = random.randint(0, 4)
    transactions_24h = random.randint(1, 20)

    failed_auth = random.randint(0, 2)

    merchant_risk = random.uniform(0.10, 0.55)

    hour = random.randint(6, 23)

    if attack_type == "account_takeover":

        amount *= random.uniform(5, 20)

        device_age = random.randint(0, 7)
        location_changed = 1
        new_beneficiary = 1

        transactions_10min = random.randint(3, 10)
        failed_auth = random.randint(2, 6)

    elif attack_type == "synthetic_identity":

        account_age = random.randint(1, 90)
        device_age = random.randint(1, 60)

        amount *= random.uniform(2, 8)

        new_beneficiary = random.choice([0, 1])

        merchant_risk = random.uniform(0.3, 0.8)

    elif attack_type == "ai_scam":

        
        device_age = random.randint(
            max(1, device_age - 100),
            device_age + 100
        )

        amount *= random.uniform(4, 15)

        new_beneficiary = 1

        transactions_10min = random.randint(1, 5)

        
        hour = random.choice([
            0, 1, 2, 3, 4, 5, 22, 23
        ])

    elif attack_type == "fake_merchant":

        amount *= random.uniform(2, 10)

        merchant_risk = random.uniform(0.6, 0.95)

        transactions_10min = random.randint(2, 8)

    elif attack_type == "agentic_abuse":

        transactions_10min = random.randint(8, 20)

        transactions_24h = random.randint(30, 100)

        amount *= random.uniform(1.5, 6)

        new_beneficiary = random.choice([0, 1])

    elif attack_type == "coordinated_fraud":

        amount *= random.uniform(1.5, 5)

        transactions_10min = random.randint(2, 8)

        transactions_24h = random.randint(15, 50)

        location_changed = random.choice([0, 1])

        merchant_risk = random.uniform(0.4, 0.9)

    transactions.append({
        "transaction_id": f"TX_{num_normal + i:06d}",
        "user_id": user["user_id"],
        "merchant_id": f"MER_{random.randint(1, 3000):04d}",

        "amount": round(amount, 2),

        "merchant_category": random.choice(MERCHANT_CATEGORIES),

        "account_age_days": account_age,
        "device_age_days": device_age,

        "location": random.choice(LOCATIONS),
        "location_changed": location_changed,

        "new_beneficiary": new_beneficiary,

        "transactions_last_10min": transactions_10min,
        "transactions_last_24h": transactions_24h,

        "failed_auth_attempts": failed_auth,

        "hour": hour,
        "day_of_week": random.randint(0, 6),

        "avg_user_transaction": round(
            user["avg_transaction"], 2
        ),

        "user_transaction_std": round(
            user["transaction_std"], 2
        ),

        "merchant_risk_score": round(
            merchant_risk, 3
        ),

        "is_fraud": 1,
        "attack_type": attack_type
    })

df = pd.DataFrame(transactions)

df = df.sample(
    frac=1,
    random_state=42
).reset_index(drop=True)

df.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\n===================================")
print("      AEGISPAY DATA GENERATOR")
print("===================================")

print(f"\nDataset created successfully!")
print(f"Total transactions: {len(df):,}")

print("\nFraud distribution:")
print(df["attack_type"].value_counts())

print("\nFraud rate:")
print(
    f"{df['is_fraud'].mean() * 100:.2f}%"
)

print(f"\nSaved to:")
print(OUTPUT_FILE)

print("\nDataset preview:")
print(df.head())
