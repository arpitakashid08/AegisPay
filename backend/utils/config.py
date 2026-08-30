from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

ML_DIR = BASE_DIR / "ml"

FRAUD_MODEL_PATH = (
    ML_DIR
    / "models"
    / "fraud_model_v2"
    / "xgboost_fraud_model_v2.pkl"
)

ANOMALY_MODEL_PATH = (
    ML_DIR
    / "models"
    / "anomaly_model"
    / "isolation_forest.pkl"
)

# Data
TRANSACTIONS_PATH = (
    ML_DIR
    / "data"
    / "raw"
    / "transactions.csv"
)

RISK_DATA_PATH = (
    ML_DIR
    / "data"
    / "processed"
    / "risk_scored_transactions.csv"
)

CAMPAIGN_DATA_PATH = (
    ML_DIR
    / "data"
    / "processed"
    / "coordinated_campaigns.csv"
)

USER_PROFILES_PATH = (
    ML_DIR
    / "data"
    / "processed"
    / "user_profiles.csv"
)