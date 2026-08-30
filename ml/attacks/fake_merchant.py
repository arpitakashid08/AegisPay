import random
import uuid


def generate_fake_merchant():

    transaction = {

        "transaction_id":
            f"MER_{uuid.uuid4().hex[:10].upper()}",

        "attack_type":
            "fake_merchant",

        
        "amount":
            round(
                random.uniform(1500, 25000),
                2
            ),

        
        "merchant_age_days":
            random.randint(1, 45),

       
        "merchant_risk_score":
            round(
                random.uniform(0.70, 0.99),
                3
            ),

        
        "transactions_last_10min":
            random.randint(8, 30),

        "transactions_last_24h":
            random.randint(100, 500),

        
        "unique_customers_24h":
            random.randint(80, 400),

       
        "refund_rate":
            round(
                random.uniform(0.15, 0.60),
                3
            ),

        
        "location_changed":
            random.randint(0, 1),

        
        "failed_auth_attempts":
            random.randint(0, 1),

        "new_beneficiary":
            random.randint(0, 1),

        "device_age_days":
            random.randint(100, 1500),

        "account_age_days":
            random.randint(200, 2500)
    }

    return transaction


if __name__ == "__main__":

    print("\n===================================")
    print("       RED TEAM: FAKE MERCHANT")
    print("===================================\n")

    attack = generate_fake_merchant()

    for key, value in attack.items():

        print(
            f"{key}: {value}"
        )