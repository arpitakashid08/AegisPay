import os
import joblib
import pandas as pd
import numpy as np

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

MODEL_PATH = os.path.join(
    BASE_DIR,
    "ml",
    "models",
    "fraud_model",
    "xgboost_fraud_model.pkl"
)

ANOMALY_MODEL_PATH = os.path.join(
    BASE_DIR,
    "ml",
    "models",
    "anomaly_model",
    "isolation_forest.pkl"
)

_xgb_bundle = None
_anomaly_bundle = None


def load_models():

    global _xgb_bundle
    global _anomaly_bundle

    if _xgb_bundle is None:

        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                f"XGBoost model not found:\n{MODEL_PATH}"
            )

        _xgb_bundle = joblib.load(MODEL_PATH)

    if _anomaly_bundle is None:

        if not os.path.exists(ANOMALY_MODEL_PATH):
            raise FileNotFoundError(
                f"Isolation Forest model not found:\n"
                f"{ANOMALY_MODEL_PATH}"
            )

        _anomaly_bundle = joblib.load(
            ANOMALY_MODEL_PATH
        )

    return _xgb_bundle, _anomaly_bundle

def safe_float(value, default=0.0):

    try:

        if value is None:
            return float(default)

        value = float(value)

        if np.isnan(value) or np.isinf(value):
            return float(default)

        return value

    except Exception:

        return float(default)


def safe_int(value, default=0):

    try:

        if value is None:
            return int(default)

        return int(value)

    except Exception:

        return int(default)

def build_transaction_dataframe(transaction):

    if hasattr(transaction, "model_dump"):

        data = transaction.model_dump()

    elif hasattr(transaction, "dict"):

        data = transaction.dict()

    elif isinstance(transaction, dict):

        data = transaction.copy()

    else:

        data = vars(transaction).copy()


    amount = safe_float(
        data.get("amount"),
        5000
    )

    avg_transaction = safe_float(
        data.get(
            "avg_user_transaction",
            data.get(
                "avg_user_transaction_amount",
                5000
            )
        ),
        5000
    )

    transaction_std = safe_float(
        data.get(
            "user_transaction_std",
            data.get(
                "transaction_std",
                2000
            )
        ),
        2000
    )

    tx_10min = safe_int(
        data.get(
            "transactions_last_10min"
        ),
        0
    )

    tx_24h = safe_int(
        data.get(
            "transactions_last_24h"
        ),
        0
    )


    if tx_10min > 0:

        transaction_velocity = (
            tx_10min * 6
        )

    else:

        transaction_velocity = (
            tx_24h / 24
        )


    row = {

        "amount": amount,

        "merchant_category":
            data.get(
                "merchant_category",
                "general"
            ),

        "account_age_days":
            safe_int(
                data.get(
                    "account_age_days"
                ),
                365
            ),

        "device_age_days":
            safe_int(
                data.get(
                    "device_age_days"
                ),
                180
            ),

        "location":
            data.get(
                "location",
                "Mumbai"
            ),

        "location_changed":
            safe_int(
                data.get(
                    "location_changed"
                ),
                0
            ),

        "new_beneficiary":
            safe_int(
                data.get(
                    "new_beneficiary"
                ),
                0
            ),

        "transactions_last_10min":
            tx_10min,

        "transactions_last_24h":
            tx_24h,

        "failed_auth_attempts":
            safe_int(
                data.get(
                    "failed_auth_attempts"
                ),
                0
            ),

        "hour":
            safe_int(
                data.get(
                    "hour"
                ),
                12
            ),

        "day_of_week":
            safe_int(
                data.get(
                    "day_of_week"
                ),
                0
            ),

        "avg_user_transaction":
            avg_transaction,

        "user_transaction_std":
            transaction_std,

        "avg_transaction":
            avg_transaction,

        "transaction_std":
            transaction_std,

        "transaction_velocity":
            transaction_velocity,

        "merchant_risk_score":
            safe_float(
                data.get(
                    "merchant_risk_score"
                ),
                0.2
            )
    }

    return pd.DataFrame([row])

def prepare_features(
    df,
    expected_features
):

    result = pd.DataFrame(
        index=df.index
    )

    aliases = {

        "avg_user_transaction": [
            "avg_transaction",
            "average_transaction",
            "avg_transaction_amount"
        ],

        "user_transaction_std": [
            "transaction_std",
            "transaction_amount_std",
            "std_transaction"
        ],

        "transaction_velocity": [
            "transactions_per_hour",
            "velocity",
            "transaction_rate"
        ],

        "velocity": [
            "transaction_velocity"
        ],

        "avg_transaction": [
            "avg_user_transaction"
        ],

        "transaction_std": [
            "user_transaction_std"
        ],

        "transactions_per_hour": [
            "transaction_velocity"
        ]
    }


    for feature in expected_features:

        if feature in df.columns:

            result[feature] = df[feature]
            continue


        found = False

        for alias in aliases.get(
            feature,
            []
        ):

            if alias in df.columns:

                result[feature] = df[alias]
                found = True
                break


        if not found:

            result[feature] = 0.0


    return result

def predict_fraud(transaction):

    xgb_bundle, anomaly_bundle = (
        load_models()
    )

    xgb_model = xgb_bundle["model"]

    expected_features = (
        xgb_bundle["features"]
    )

    anomaly_model = (
        anomaly_bundle["model"]
    )

    scaler = (
        anomaly_bundle["scaler"]
    )

    anomaly_features = (
        anomaly_bundle["features"]
    )


    df = build_transaction_dataframe(
        transaction
    )

    X_xgb = prepare_features(
        df,
        expected_features
    )

    fraud_probability = float(
        xgb_model.predict_proba(
            X_xgb
        )[0][1]
    ) * 100

    X_anomaly = prepare_features(
        df,
        anomaly_features
    )

    X_scaled = scaler.transform(
        X_anomaly
    )

    raw_anomaly = float(
        anomaly_model.decision_function(
            X_scaled
        )[0]
    )


    anomaly_score = (
        1.0 /
        (
            1.0 +
            np.exp(
                np.clip(
                    raw_anomaly * 10,
                    -50,
                    50
                )
            )
        )
    ) * 100


    anomaly_score = float(
        np.clip(
            anomaly_score,
            0,
            100
        )
    )

    if hasattr(
        transaction,
        "model_dump"
    ):

        data = transaction.model_dump()

    elif isinstance(
        transaction,
        dict
    ):

        data = transaction

    else:

        data = vars(transaction)


    amount = safe_float(
        data.get("amount"),
        5000
    )

    avg_amount = safe_float(
        data.get(
            "avg_user_transaction"
        ),
        5000
    )

    failed_auth = safe_int(
        data.get(
            "failed_auth_attempts"
        ),
        0
    )

    velocity = safe_int(
        data.get(
            "transactions_last_10min"
        ),
        0
    )

    location_changed = safe_int(
        data.get(
            "location_changed"
        ),
        0
    )

    new_beneficiary = safe_int(
        data.get(
            "new_beneficiary"
        ),
        0
    )


    behavior_risk = 0.0


    if avg_amount > 0:

        ratio = (
            amount /
            avg_amount
        )

        if ratio >= 5:

            behavior_risk += 40

        elif ratio >= 3:

            behavior_risk += 25

        elif ratio >= 2:

            behavior_risk += 15


    if failed_auth >= 5:

        behavior_risk += 20

    elif failed_auth >= 3:

        behavior_risk += 12


    if velocity >= 5:

        behavior_risk += 20

    elif velocity >= 3:

        behavior_risk += 10


    if location_changed:

        behavior_risk += 10


    if new_beneficiary:

        behavior_risk += 10


    behavior_score = float(
        np.clip(
            behavior_risk,
            0,
            100
        )
    )

    merchant_risk = safe_float(
        data.get(
            "merchant_risk_score"
        ),
        0.2
    )

    graph_risk = (
        merchant_risk * 100
    )


    if new_beneficiary:

        graph_risk += 10


    if location_changed:

        graph_risk += 5


    graph_risk = float(
        np.clip(
            graph_risk,
            0,
            100
        )
    )

    risk_score = (

        0.50 *
        fraud_probability

        +

        0.20 *
        anomaly_score

        +

        0.20 *
        behavior_score

        +

        0.10 *
        graph_risk
    )


    risk_score = float(
        np.clip(
            risk_score,
            0,
            100
        )
    )

    if risk_score >= 75:

        decision = "BLOCK"
        risk_level = "CRITICAL"

    elif risk_score >= 45:

        decision = "REVIEW"
        risk_level = "HIGH"

    elif risk_score >= 25:

        decision = "REVIEW"
        risk_level = "MEDIUM"

    else:

        decision = "ALLOW"
        risk_level = "LOW"

    explanation = []


    if fraud_probability >= 70:

        explanation.append(
            "ML model detected a high probability of fraud."
        )

    elif fraud_probability >= 40:

        explanation.append(
            "ML model detected elevated fraud probability."
        )


    if anomaly_score >= 70:

        explanation.append(
            "Transaction behaviour is highly anomalous."
        )


    if behavior_score >= 50:

        explanation.append(
            "Transaction behaviour differs significantly from normal activity."
        )


    if graph_risk >= 60:

        explanation.append(
            "Merchant/network relationships indicate elevated risk."
        )


    if amount > avg_amount * 3:

        explanation.append(
            "Transaction amount is significantly higher than the user's normal average."
        )


    if failed_auth >= 3:

        explanation.append(
            "Multiple failed authentication attempts were detected."
        )


    if velocity >= 3:

        explanation.append(
            "High transaction velocity was detected."
        )


    if location_changed:

        explanation.append(
            "A recent location change increases transaction risk."
        )


    if new_beneficiary:

        explanation.append(
            "Transaction involves a new beneficiary."
        )


    if not explanation:

        explanation.append(
            "No significant fraud indicators detected."
        )


    return {

        "fraud_probability":
            round(
                fraud_probability,
                2
            ),

        "anomaly_score":
            round(
                anomaly_score,
                2
            ),

        "behavior_score":
            round(
                behavior_score,
                2
            ),

        "graph_risk":
            round(
                graph_risk,
                2
            ),

        "risk_score":
            round(
                risk_score,
                2
            ),

        "risk_level":
            risk_level,

        "decision":
            decision,

        "explanation":
            explanation,

        "details": {

            "model":
                "XGBoost + Isolation Forest",

            "ml_features":
                len(expected_features),

            "anomaly_features":
                len(anomaly_features),

            "transaction_velocity":
                (
                    velocity * 6
                    if velocity > 0
                    else 0
                ),

            "avg_user_transaction":
                avg_amount,

            "amount":
                amount,

            "merchant_risk_score":
                merchant_risk
        }
    }

def analyze_transaction(transaction):

    return predict_fraud(
        transaction
    )

class MLService:

    def fraud_probability(
        self,
        transaction
    ):

        return predict_fraud(
            transaction
        )["fraud_probability"]


    def anomaly_score(
        self,
        transaction
    ):

        return predict_fraud(
            transaction
        )["anomaly_score"]


ml_service = MLService()