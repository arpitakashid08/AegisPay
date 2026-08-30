import random
import uuid


def generate_account_takeover():

    transaction = {
        "transaction_id": f"ATK_{uuid.uuid4().hex[:10].upper()}",

        "attack_type": "account_takeover",

        # Large but not impossibly large transaction
        "amount": round(
            random.uniform(15000, 100000),
            2
        ),

        # Compromised account often uses
        # a recently registered device
        "device_age_days": random.randint(0, 10),

        # Account itself may be old
        "account_age_days": random.randint(
            180,
            2500
        ),

        # Location suddenly changes
        "location_changed": 1,

        # Attacker adds their own destination
        "new_beneficiary": 1,

        # Multiple rapid transactions
        "transactions_last_10min": random.randint(
            3,
            10
        ),

        "transactions_last_24h": random.randint(
            5,
            25
        ),

        # Authentication failures before success
        "failed_auth_attempts": random.randint(
            2,
            6
        ),

        # Potentially risky merchant
        "merchant_risk_score": round(
            random.uniform(0.30, 0.80),
            3
        )
    }

    return transaction


if __name__ == "__main__":

    print("\n===================================")
    print("     RED TEAM: ACCOUNT TAKEOVER")
    print("===================================\n")

    attack = generate_account_takeover()

    for key, value in attack.items():
        print(f"{key}: {value}")