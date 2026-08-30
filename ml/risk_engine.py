import joblib
import numpy as np
import pandas as pd
import networkx as nx

DATA_PATH = "data/processed/behavior_scored_transactions.csv"

XGBOOST_MODEL_PATH = (
    "models/fraud_model/xgboost_fraud_model.pkl"
)

ANOMALY_MODEL_PATH = (
    "models/anomaly_model/isolation_forest.pkl"
)

OUTPUT_PATH = (
    "data/processed/risk_scored_transactions.csv"
)

MIN_CAMPAIGN_ACCOUNTS = 5
MIN_AMOUNT_SIMILARITY = 0.70
MIN_TEMPORAL_CLUSTER = 0.50
MIN_CAMPAIGN_CONFIDENCE = 65

print("\nLoading transaction data...")

df = pd.read_csv(DATA_PATH)

print(f"Dataset size: {df.shape}")

required_columns = [
    "transaction_id",
    "user_id",
    "merchant_id",
    "amount",
    "account_age_days",
    "device_age_days",
    "location_changed",
    "new_beneficiary",
    "transactions_last_10min",
    "transactions_last_24h",
    "failed_auth_attempts",
    "hour",
    "merchant_risk_score",
    "attack_type",
    "behavior_score"
]


missing_columns = [
    col
    for col in required_columns
    if col not in df.columns
]


if missing_columns:

    raise ValueError(
        "\nMissing required columns:\n"
        +
        "\n".join(
            f" - {col}"
            for col in missing_columns
        )
    )

print("\nLoading XGBoost model...")

xgb_bundle = joblib.load(
    XGBOOST_MODEL_PATH
)

xgb_model = xgb_bundle["model"]
xgb_features = xgb_bundle["features"]


missing_xgb = [
    col
    for col in xgb_features
    if col not in df.columns
]

if missing_xgb:

    raise ValueError(
        "\nXGBoost requires missing features:\n"
        +
        "\n".join(
            f" - {col}"
            for col in missing_xgb
        )
    )

print("Loading Isolation Forest...")

anomaly_bundle = joblib.load(
    ANOMALY_MODEL_PATH
)

anomaly_model = anomaly_bundle["model"]
scaler = anomaly_bundle["scaler"]
anomaly_features = anomaly_bundle["features"]


missing_anomaly = [
    col
    for col in anomaly_features
    if col not in df.columns
]

if missing_anomaly:

    raise ValueError(
        "\nIsolation Forest requires missing features:\n"
        +
        "\n".join(
            f" - {col}"
            for col in missing_anomaly
        )
    )

print("\nCalculating fraud probabilities...")

X_xgb = df[xgb_features]

fraud_probability = (
    xgb_model
    .predict_proba(X_xgb)[:, 1]
)

df["fraud_probability"] = (
    fraud_probability * 100
)

print("Calculating anomaly scores...")

X_anomaly = df[anomaly_features]

X_scaled = scaler.transform(
    X_anomaly
)

raw_anomaly = (
    anomaly_model
    .decision_function(X_scaled)
)


raw_min = raw_anomaly.min()
raw_max = raw_anomaly.max()

raw_range = (
    raw_max
    -
    raw_min
)


if raw_range < 1e-9:

    anomaly_score = np.zeros(
        len(df)
    )

else:

    anomaly_score = (
        1
        -
        (
            (raw_anomaly - raw_min)
            /
            raw_range
        )
    )


df["anomaly_score"] = (
    anomaly_score * 100
)

print("Loading behavioral scores...")

df["behavior_score"] = (
    pd.to_numeric(
        df["behavior_score"],
        errors="coerce"
    )
    .fillna(0)
    .clip(0, 100)
)

print("\nBuilding transaction network...")


G = nx.Graph()

for row in df[
    [
        "user_id",
        "merchant_id"
    ]
].itertuples(index=False):

    user = row.user_id
    merchant = row.merchant_id

    G.add_node(
        user,
        node_type="user"
    )

    G.add_node(
        merchant,
        node_type="merchant"
    )

    G.add_edge(
        user,
        merchant
    )

print("Calculating merchant network features...")


merchant_stats = (
    df.groupby("merchant_id")
    .agg(
        merchant_accounts=(
            "user_id",
            "nunique"
        ),
        merchant_transactions=(
            "transaction_id",
            "count"
        ),
        merchant_avg_amount=(
            "amount",
            "mean"
        ),
        merchant_std_amount=(
            "amount",
            "std"
        )
    )
    .reset_index()
)


df = df.merge(
    merchant_stats,
    on="merchant_id",
    how="left"
)


df["merchant_std_amount"] = (
    df["merchant_std_amount"]
    .fillna(0)
)
print("Calculating amount similarity...")


df["amount_similarity"] = (

    1
    -
    (
        abs(
            df["amount"]
            -
            df["merchant_avg_amount"]
        )
        /
        (
            df["merchant_avg_amount"]
            +
            1
        )
    )

)


df["amount_similarity"] = (
    df["amount_similarity"]
    .clip(0, 1)
)

print("Calculating temporal clustering...")


merchant_hour_counts = (
    df.groupby(
        [
            "merchant_id",
            "hour"
        ]
    )[
        "transaction_id"
    ]
    .transform("count")
)


merchant_total_counts = (
    df.groupby(
        "merchant_id"
    )[
        "transaction_id"
    ]
    .transform("count")
)


df["temporal_clustering"] = (

    merchant_hour_counts
    /
    (
        merchant_total_counts
        +
        1e-9
    )

)


df["temporal_clustering"] = (
    df["temporal_clustering"]
    .clip(0, 1)
)

df["campaign_member"] = 0

df["campaign_id"] = "NONE"

df["campaign_confidence"] = 0.0

print("Detecting coordinated campaigns...")


candidate_merchants = (
    merchant_stats[
        merchant_stats[
            "merchant_accounts"
        ]
        >=
        MIN_CAMPAIGN_ACCOUNTS
    ]["merchant_id"]
    .tolist()
)


campaign_counter = 0


for merchant_id in candidate_merchants:

    merchant_rows = df[
        df["merchant_id"]
        ==
        merchant_id
    ].copy()

    account_count = (
        merchant_rows["user_id"]
        .nunique()
    )


    if account_count < MIN_CAMPAIGN_ACCOUNTS:

        continue

    merchant_mean = (
        merchant_rows["amount"]
        .mean()
    )


    if merchant_mean <= 0:

        continue


    merchant_rows[
        "campaign_amount_similarity"
    ] = (

        1
        -
        (
            abs(
                merchant_rows["amount"]
                -
                merchant_mean
            )
            /
            (
                merchant_mean
                +
                1
            )
        )

    ).clip(0, 1)


    amount_candidates = merchant_rows[
        merchant_rows[
            "campaign_amount_similarity"
        ]
        >=
        MIN_AMOUNT_SIMILARITY
    ].copy()


    if (
        amount_candidates["user_id"]
        .nunique()
        <
        MIN_CAMPAIGN_ACCOUNTS
    ):

        continue

    hour_counts = (
        amount_candidates["hour"]
        .value_counts()
    )


    if len(hour_counts) == 0:

        continue


    dominant_hour = (
        hour_counts
        .idxmax()
    )


    dominant_count = (
        hour_counts
        .max()
    )


    temporal_score = (
        dominant_count
        /
        len(amount_candidates)
    )

    suspicious_flags = (

        amount_candidates[
            "new_beneficiary"
        ].astype(int)

        +

        amount_candidates[
            "location_changed"
        ].astype(int)

        +

        (
            amount_candidates[
                "failed_auth_attempts"
            ]
            >=
            2
        ).astype(int)

        +

        (
            amount_candidates[
                "transactions_last_10min"
            ]
            >=
            3
        ).astype(int)

    )


    suspicious_ratio = (
        suspicious_flags.mean()
    )

    merchant_risk = (
        amount_candidates[
            "merchant_risk_score"
        ]
        .mean()
    )

    amount_component = (

        amount_candidates[
            "campaign_amount_similarity"
        ].mean()

        *

        25

    )


    temporal_component = (
        temporal_score
        *
        25
    )


    account_component = min(
        account_count / 10,
        1
    ) * 20


    behavior_component = (
        min(
            suspicious_ratio,
            1
        )
        *
        15
    )


    merchant_component = (
        np.clip(
            merchant_risk,
            0,
            1
        )
        *
        15
    )


    campaign_confidence = (

        amount_component

        +

        temporal_component

        +

        account_component

        +

        behavior_component

        +

        merchant_component

    )

    if (
        temporal_score
        <
        MIN_TEMPORAL_CLUSTER
    ):

        continue


    if (
        campaign_confidence
        <
        MIN_CAMPAIGN_CONFIDENCE
    ):

        continue

    campaign_counter += 1


    campaign_id = (
        f"CAM_{campaign_counter:04d}"
    )


    campaign_indices = (
        amount_candidates.index
    )


    df.loc[
        campaign_indices,
        "campaign_member"
    ] = 1


    df.loc[
        campaign_indices,
        "campaign_id"
    ] = campaign_id


    df.loc[
        campaign_indices,
        "campaign_confidence"
    ] = round(
        campaign_confidence,
        2
    )

print(
    f"Detected campaigns: "
    f"{campaign_counter}"
)

campaign_member_counts = (
    df[
        df["campaign_member"] == 1
    ]
    .groupby("campaign_id")[
        "user_id"
    ]
    .transform("nunique")
)


df["campaign_member_count"] = (
    campaign_member_counts
    .fillna(0)
)

print("Calculating graph risk...")

merchant_concentration = (
    (
        df["merchant_accounts"]
        >=
        MIN_CAMPAIGN_ACCOUNTS
    )
    .astype(float)
)


merchant_concentration *= 20

amount_signal = (
    df["amount_similarity"]
    *
    20
)

temporal_signal = (
    df["temporal_clustering"]
    *
    20
)

campaign_signal = (
    df["campaign_member"]
    *
    40
)

df["graph_risk_score"] = (

    merchant_concentration

    +

    amount_signal

    +

    temporal_signal

    +

    campaign_signal

)


df["graph_risk_score"] = (
    df["graph_risk_score"]
    .clip(0, 100)
    .round(2)
)

def graph_reason(row):

    reasons = []


    if row["campaign_member"] == 1:

        reasons.append(
            "Confirmed coordinated campaign"
        )


    if (
        row["merchant_accounts"]
        >=
        MIN_CAMPAIGN_ACCOUNTS
    ):

        reasons.append(
            f'{int(row["merchant_accounts"])} '
            "accounts connected to merchant"
        )


    if (
        row["amount_similarity"]
        >=
        MIN_AMOUNT_SIMILARITY
    ):

        reasons.append(
            "Similar transaction amounts"
        )


    if (
        row["temporal_clustering"]
        >=
        MIN_TEMPORAL_CLUSTER
    ):

        reasons.append(
            "Strong temporal concentration"
        )


    if len(reasons) == 0:

        return (
            "No significant network pattern"
        )


    return " | ".join(reasons)


df["graph_explanation"] = (
    df.apply(
        graph_reason,
        axis=1
    )
)
print(
    "\nRunning integrated Risk Engine..."
)

XGB_WEIGHT = 0.40

ANOMALY_WEIGHT = 0.20

BEHAVIOR_WEIGHT = 0.20

GRAPH_WEIGHT = 0.20


df["risk_score"] = (

    XGB_WEIGHT
    *
    df["fraud_probability"]

    +

    ANOMALY_WEIGHT
    *
    df["anomaly_score"]

    +

    BEHAVIOR_WEIGHT
    *
    df["behavior_score"]

    +

    GRAPH_WEIGHT
    *
    df["graph_risk_score"]

)

campaign_boost = np.where(

    (
        df["campaign_member"] == 1
    )
    &
    (
        df["campaign_confidence"]
        >=
        75
    ),

    10,

    0

)


df["risk_score"] += (
    campaign_boost
)


df["risk_score"] = (
    df["risk_score"]
    .clip(0, 100)
    .round(2)
)

def make_decision(row):

    score = row["risk_score"]

    fraud_score = (
        row["fraud_probability"]
    )

    graph_score = (
        row["graph_risk_score"]
    )

    campaign = (
        row["campaign_member"]
    )

    confidence = (
        row["campaign_confidence"]
    )

    if (
        campaign == 1
        and
        confidence >= 75
        and
        fraud_score >= 70
    ):

        return "BLOCK"

    if score >= 75:

        return "BLOCK"

    if (
        graph_score >= 80
        and
        score >= 60
    ):

        return "BLOCK"

    if score >= 45:

        return "REVIEW"

    return "ALLOW"


df["decision"] = (
    df.apply(
        make_decision,
        axis=1
    )
)

def risk_level(score):

    if score >= 75:

        return "CRITICAL"

    elif score >= 45:

        return "HIGH"

    elif score >= 25:

        return "MEDIUM"

    else:

        return "LOW"


df["risk_level"] = (
    df["risk_score"]
    .apply(risk_level)
)

df.to_csv(
    OUTPUT_PATH,
    index=False
)

print(
    "\n=========================================="
)

print(
    "     AEGISPAY INTEGRATED RISK ENGINE V3"
)

print(
    "=========================================="
)


print(
    f"\nAverage risk score: "
    f"{df['risk_score'].mean():.2f}"
)


print(
    f"Median risk score: "
    f"{df['risk_score'].median():.2f}"
)


print(
    f"\nAverage graph risk: "
    f"{df['graph_risk_score'].mean():.2f}"
)

print(
    "\nDecision distribution:"
)

print(
    df["decision"]
    .value_counts()
)

print(
    "\nDecision by transaction type:"
)

print(
    pd.crosstab(
        df["attack_type"],
        df["decision"]
    )
)

print(
    "\nRisk level distribution:"
)

print(
    df["risk_level"]
    .value_counts()
)

print(
    "\n=========================================="
)

print(
    "        NETWORK DETECTION SUMMARY"
)

print(
    "=========================================="
)


campaign_transactions = df[
    df["campaign_member"] == 1
]


high_network = df[
    df["graph_risk_score"] >= 75
]


print(
    f"\nDetected campaigns: "
    f"{campaign_counter}"
)


print(
    f"Campaign transactions: "
    f"{len(campaign_transactions)}"
)


print(
    f"High network-risk transactions: "
    f"{len(high_network)}"
)

if campaign_counter > 0:

    print(
        "\nDetected campaign details:"
    )


    campaign_summary = (

        campaign_transactions

        .groupby("campaign_id")

        .agg(

            accounts=(
                "user_id",
                "nunique"
            ),

            transactions=(
                "transaction_id",
                "count"
            ),

            merchants=(
                "merchant_id",
                "nunique"
            ),

            avg_amount=(
                "amount",
                "mean"
            ),

            avg_graph_risk=(
                "graph_risk_score",
                "mean"
            ),

            avg_confidence=(
                "campaign_confidence",
                "mean"
            )

        )

    )


    print(
        campaign_summary
        .round(2)
    )


CAMPAIGN_OUTPUT = (
    "data/processed/"
    "coordinated_campaigns.csv"
)


if campaign_counter > 0:

    campaign_transactions[
        [
            "campaign_id",
            "transaction_id",
            "user_id",
            "merchant_id",
            "amount",
            "hour",
            "merchant_accounts",
            "amount_similarity",
            "temporal_clustering",
            "campaign_confidence",
            "graph_risk_score",
            "decision"
        ]
    ].to_csv(
        CAMPAIGN_OUTPUT,
        index=False
    )

print(
    f"\nSaved to: "
    f"{OUTPUT_PATH}"
)


if campaign_counter > 0:

    print(
        f"Campaign report saved to: "
        f"{CAMPAIGN_OUTPUT}"
    )


print(
    "\n=========================================="
)

print(
    "AegisPay Integrated Risk Engine V3 complete."
)

print(
    "==========================================\n"
)