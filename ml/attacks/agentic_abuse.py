import random
import uuid


def generate_agentic_abuse():

    transaction = {

        "transaction_id":
            f"AGT_{uuid.uuid4().hex[:10].upper()}",

        "attack_type":
            "agentic_abuse",

        # Automated agents can operate with
        # varied transaction sizes.
        "amount":
            round(
                random.uniform(1000, 50000),
                2
            ),

        # Account can be legitimate/old.
        "account_age_days":
            random.randint(200, 2500),

        "device_age_days":
            random.randint(100, 1500),

        # Extremely high transaction velocity.
        "transactions_last_10min":
            random.randint(20, 100),

        "transactions_last_24h":
            random.randint(200, 1000),

        # Agent interacts with many destinations.
        "unique_beneficiaries_24h":
            random.randint(20, 150),

        # Very short time between actions.
        "avg_seconds_between_transactions":
            random.randint(1, 8),

        # Automation indicator.
        "automation_score":
            round(
                random.uniform(0.80, 1.0),
                3
            ),

        # Agent may make decisions at unusual hours.
        "unusual_hour":
            random.randint(0, 1),

        # Authentication itself can remain clean.
        "failed_auth_attempts":
            random.randint(0, 2),

        # Merchant risk can vary.
        "merchant_risk_score":
            round(
                random.uniform(0.30, 0.90),
                3
            ),

        "new_beneficiary":
            random.randint(0, 1),

        "location_changed":
            random.randint(0, 1)
    }

    return transaction


if __name__ == "__main__":

    print("\n===================================")
    print("       RED TEAM: AGENTIC ABUSE")
    print("===================================\n")

    attack = generate_agentic_abuse()

    for key, value in attack.items():

        print(
            f"{key}: {value}"
        )