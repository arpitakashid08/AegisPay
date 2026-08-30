import random
import uuid


def generate_synthetic_identity():

    transaction = {

        "transaction_id":
            f"SYN_{uuid.uuid4().hex[:10].upper()}",

        "attack_type":
            "synthetic_identity",

        
        "amount":
            round(random.uniform(5000, 30000), 2),

        
        "account_age_days":
            random.randint(5, 90),

        
        "device_age_days":
            random.randint(1, 30),

        
        "identity_mismatch":
            random.randint(1, 3),

       
        "transactions_last_10min":
            random.randint(1, 3),

        "transactions_last_24h":
            random.randint(2, 8),

        
        "failed_auth_attempts":
            random.randint(0, 3),

        
        "merchant_risk_score":
            round(random.uniform(0.25, 0.75), 3),

        
        "new_beneficiary":
            random.randint(0, 1),

        
        "location_changed":
            random.randint(0, 1)
    }

    return transaction


if __name__ == "__main__":

    print("\n===================================")
    print("   RED TEAM: SYNTHETIC IDENTITY")
    print("===================================\n")

    attack = generate_synthetic_identity()

    for key, value in attack.items():

        print(
            f"{key}: {value}"
        )
