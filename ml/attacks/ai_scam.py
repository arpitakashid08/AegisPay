import random
import uuid


def generate_ai_scam():

    transaction = {

        "transaction_id":
            f"AIS_{uuid.uuid4().hex[:10].upper()}",

        "attack_type":
            "ai_scam",

        
        "amount":
            round(random.uniform(8000, 60000), 2),

       
        "account_age_days":
            random.randint(300, 2500),

        "device_age_days":
            random.randint(100, 1500),

        
        "user_authorized":
            1,

        
        "social_engineering_score":
            round(random.uniform(0.65, 1.0), 3),

       
        "new_beneficiary":
            1,

        
        "beneficiary_age_days":
            random.randint(0, 7),

        
        "transactions_last_10min":
            random.randint(0, 2),

        "transactions_last_24h":
            random.randint(2, 8),

       
        "failed_auth_attempts":
            random.randint(0, 1),

        
        "merchant_risk_score":
            round(random.uniform(0.35, 0.85), 3),

        "location_changed":
            0
    }

    return transaction


if __name__ == "__main__":

    print("\n===================================")
    print("        RED TEAM: AI SCAM")
    print("===================================\n")

    attack = generate_ai_scam()

    for key, value in attack.items():

        print(
            f"{key}: {value}"
        )