import joblib
import pandas as pd
import numpy as np
import shap

MODEL_PATH = (
    "models/fraud_model_v2/"
    "xgboost_fraud_model_v2.pkl"
)
print("\nLoading AegisPay ML v2...")

bundle = joblib.load(
    MODEL_PATH
)

model = bundle["model"]

features = bundle["features"]


def build_features(transaction):

    df = pd.DataFrame(
        [transaction]
    )

    df["amount_deviation"] = (
        abs(
            df["amount"]
            -
            df["avg_user_transaction"]
        )
        /
        (
            df["user_transaction_std"]
            + 1
        )
    )

    df["transaction_velocity"] = (
        df["transactions_last_10min"]
        /
        (
            df["transactions_last_24h"]
            + 1
        )
    )

    df["device_account_age_ratio"] = (
        df["device_age_days"]
        /
        (
            df["account_age_days"]
            + 1
        )
    )

    df["auth_risk"] = np.minimum(
        df["failed_auth_attempts"] / 5,
        1
    )

    df["velocity_pressure"] = np.minimum(
        df["transactions_last_10min"] / 10,
        1
    )

    df["beneficiary_location_risk"] = (
        df["new_beneficiary"]
        *
        df["location_changed"]
    )

    for feature in features:

        if feature not in df.columns:

            df[feature] = 0


    return df[features]
print(
    "Initializing SHAP explainer..."
)

explainer = shap.TreeExplainer(
    model
)

def explain(transaction):

    X = build_features(
        transaction
    )


    probability = (
        model
        .predict_proba(X)[0][1]
    )

    shap_values = (
        explainer
        .shap_values(X)
    )


    values = np.asarray(
        shap_values
    )
    if values.ndim == 3:

        values = values[0, :, 1]

    elif values.ndim == 2:

        values = values[0]

    explanation = pd.DataFrame({

        "feature": features,

        "value": X.iloc[0].values,

        "shap_value": values

    })


    explanation["impact"] = (
        explanation["shap_value"]
        .abs()
    )


    explanation = (
        explanation
        .sort_values(
            "impact",
            ascending=False
        )
        .reset_index(drop=True)
    )


    return (
        probability,
        explanation
    )

if __name__ == "__main__":

    transaction = {

        "amount": 50000,

        "account_age_days": 700,

        "device_age_days": 8,

        "location_changed": 1,

        "new_beneficiary": 1,

        "transactions_last_10min": 7,

        "transactions_last_24h": 20,

        "failed_auth_attempts": 5,

        "hour": 3,

        "day_of_week": 2,

        "avg_user_transaction": 5000,

        "user_transaction_std": 1500,

        "merchant_risk_score": 0.70
    }

    probability, explanation = explain(
        transaction
    )

    print(
        "\n=========================================="
    )

    print(
        "       AEGISPAY AI EXPLANATION"
    )

    print(
        "=========================================="
    )

    print(
        f"\nFraud Probability: "
        f"{probability * 100:.2f}%"
    )

    print(
        "\nTop Risk Factors:"
    )

    print(
        "------------------------------------------"
    )


    for _, row in (
        explanation
        .head(8)
        .iterrows()
    ):

        shap_value = row[
            "shap_value"
        ]


        if shap_value > 0:

            direction = "↑"

            description = (
                "increases risk"
            )

        else:

            direction = "↓"

            description = (
                "decreases risk"
            )


        print(
            f"{direction} "
            f"{row['feature']:<30} "
            f"{shap_value:+.4f} "
            f"({description})"
        )

    print(
        "\n------------------------------------------"
    )

    print(
        "Feature Values:"
    )

    print(
        "------------------------------------------"
    )


    for _, row in (
        explanation
        .head(8)
        .iterrows()
    ):

        value = row["value"]


        if isinstance(
            value,
            (float, np.floating)
        ):

            print(
                f"{row['feature']:<30}"
                f"{value:.4f}"
            )

        else:

            print(
                f"{row['feature']:<30}"
                f"{value}"
            )

    print(
        "\n=========================================="
    )

    print(
        "AegisPay explanation generated."
    )

    print(
        "==========================================\n"
    )