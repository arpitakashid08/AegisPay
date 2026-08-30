import random
import uuid
import pandas as pd


def generate_coordinated_fraud(
    number_of_accounts=6
):

    campaign_id = (
        f"CAM_{uuid.uuid4().hex[:8].upper()}"
    )

    merchant_id = (
        f"MERCHANT_{uuid.uuid4().hex[:6].upper()}"
    )

    transactions = []

    for i in range(number_of_accounts):

        user_id = (
            f"USR_{random.randint(0, 9999):05d}"
        )

       
        base_amount = random.uniform(
            4000,
            8000
        )

        amount = round(
            base_amount
            + random.uniform(-300, 300),
            2
        )

        transaction = {

            "transaction_id":
                f"COORD_{uuid.uuid4().hex[:10].upper()}",

            "campaign_id":
                campaign_id,

            "attack_type":
                "coordinated_fraud",

            "user_id":
                user_id,

            "merchant_id":
                merchant_id,

            "amount":
                amount,

            
            "account_age_days":
                random.randint(
                    300,
                    2000
                ),

            "device_age_days":
                random.randint(
                    100,
                    1200
                ),

            
            "transactions_last_10min":
                random.randint(1, 3),

            "transactions_last_24h":
                random.randint(3, 10),

            "failed_auth_attempts":
                random.randint(0, 1),

            "merchant_risk_score":
                round(
                    random.uniform(
                        0.20,
                        0.50
                    ),
                    3
                ),

            "new_beneficiary":
                random.randint(0, 1),

            "location_changed":
                0,

            
            "shared_merchant":
                1,

            "campaign_member_count":
                number_of_accounts,

            "time_cluster":
                random.randint(
                    0,
                    2
                )
        }

        transactions.append(
            transaction
        )

    return pd.DataFrame(
        transactions
    )


if __name__ == "__main__":

    print("\n===================================")
    print("    RED TEAM: COORDINATED FRAUD")
    print("===================================\n")

    campaign = generate_coordinated_fraud()

    print(
        f"Campaign ID: "
        f"{campaign['campaign_id'].iloc[0]}"
    )

    print(
        f"Merchant: "
        f"{campaign['merchant_id'].iloc[0]}"
    )

    print(
        f"Accounts involved: "
        f"{len(campaign)}"
    )

    print("\nTransactions:\n")

    print(
        campaign[
            [
                "user_id",
                "amount",
                "account_age_days",
                "transactions_last_10min",
                "merchant_risk_score",
                "shared_merchant",
                "campaign_member_count",
                "time_cluster"
            ]
        ]
        .to_string(index=False)
    )