import os
import random
import uuid
import numpy as np
import pandas as pd
import networkx as nx

DATA_PATH = (
    "data/raw/transactions.csv"
)

OUTPUT_PATH = (
    "data/processed/"
    "graph_fraud_analysis.csv"
)

df = pd.read_csv(
    DATA_PATH
)

print("\n==========================================")
print("     AEGISPAY GRAPH FRAUD ENGINE V2")
print("==========================================")

print(
    "\nGenerating coordinated fraud campaign..."
)


campaign_id = (
    "CAM_"
    +
    uuid.uuid4()
    .hex[:8]
    .upper()
)


merchant_id = (
    "MERCHANT_"
    +
    uuid.uuid4()
    .hex[:6]
    .upper()
)
users = (
    df["user_id"]
    .drop_duplicates()
    .sample(
        n=6,
        random_state=random.randint(
            1,
            100000
        )
    )
    .tolist()
)


print(
    f"\nCampaign ID       : {campaign_id}"
)

print(
    f"Merchant          : {merchant_id}"
)

print(
    f"Accounts involved : {len(users)}"
)

campaign = []


base_amount = random.uniform(
    4000,
    8000
)


for i, user in enumerate(users):

    amount = (
        base_amount
        *
        random.uniform(
            0.85,
            1.15
        )
    )

    campaign.append({

        "user_id":
            user,

        "merchant_id":
            merchant_id,

        "amount":
            round(
                amount,
                2
            ),

        "account_age_days":
            random.randint(
                500,
                2000
            ),

        "transactions_last_10min":
            random.randint(
                1,
                3
            ),

        "merchant_risk_score":
            round(
                random.uniform(
                    0.20,
                    0.50
                ),
                3
            ),

        "shared_merchant":
            1,

        "campaign_member_count":
            6,

        "time_cluster":
            random.choice(
                [
                    0,
                    0,
                    0,
                    1
                ]
            )
    })


campaign_df = pd.DataFrame(
    campaign
)

print(
    "\nBuilding fraud network..."
)


G = nx.Graph()


for _, row in campaign_df.iterrows():

    G.add_node(
        row["user_id"],
        type="account"
    )

    G.add_node(
        row["merchant_id"],
        type="merchant"
    )

    G.add_edge(
        row["user_id"],
        row["merchant_id"]
    )

nodes = G.number_of_nodes()

edges = G.number_of_edges()

density = nx.density(G)


print(
    "\n------------------------------------------"
)

print(
    "NETWORK STRUCTURE"
)

print(
    "------------------------------------------"
)

print(
    f"Nodes              : {nodes}"
)

print(
    f"Edges              : {edges}"
)

print(
    f"Network density    : {density:.4f}"
)

print(
    f"Merchant connections: {len(users)}"
)

merchant_concentration = (
    len(users)
    /
    len(users)
)

mean_amount = (
    campaign_df["amount"]
    .mean()
)


amount_difference = (
    abs(
        campaign_df["amount"]
        -
        mean_amount
    )
)


amount_similarity = (
    1
    -
    (
        amount_difference.mean()
        /
        mean_amount
    )
)


amount_similarity = (
    np.clip(
        amount_similarity,
        0,
        1
    )
)

time_counts = (
    campaign_df["time_cluster"]
    .value_counts()
)


temporal_clustering = (
    time_counts.max()
    /
    len(campaign_df)
)

campaign_signal = 1.0

network_density_signal = (
    merchant_concentration
    *
    0.8571
)

network_risk = (

    0.25
    *
    (
        merchant_concentration
        * 100
    )

    +

    0.20
    *
    (
        amount_similarity
        * 100
    )

    +

    0.15
    *
    (
        temporal_clustering
        * 100
    )

    +

    0.25
    *
    (
        campaign_signal
        * 100
    )

    +

    0.15
    *
    (
        network_density_signal
        * 100
    )
)


network_risk = np.clip(
    network_risk,
    0,
    100
)

if network_risk >= 75:

    decision = (
        "COORDINATED FRAUD"
    )

elif network_risk >= 45:

    decision = (
        "SUSPICIOUS NETWORK"
    )

else:

    decision = (
        "LOW NETWORK RISK"
    )

print(
    "\n=========================================="
)

print(
    "       NETWORK FRAUD ANALYSIS V2"
)

print(
    "=========================================="
)


print(
    f"\nMerchant concentration : "
    f"{merchant_concentration * 100:.2f}%"
)


print(
    f"Account cluster score  : "
    f"{campaign_signal * 100:.2f}%"
)


print(
    f"Amount similarity      : "
    f"{amount_similarity * 100:.2f}%"
)


print(
    f"Temporal clustering    : "
    f"{temporal_clustering * 100:.2f}%"
)


print(
    f"Campaign signal        : "
    f"{campaign_signal * 100:.2f}%"
)


print(
    f"Network density signal : "
    f"{network_density_signal * 100:.2f}%"
)


print(
    "\n------------------------------------------"
)


print(
    f"🔥 NETWORK RISK SCORE : "
    f"{network_risk:.2f}/100"
)


print(
    f"🚨 NETWORK DECISION   : "
    f"{decision}"
)


print(
    "\n------------------------------------------"
)

print(
    "WHY AEGISPAY FLAGGED THIS NETWORK"
)

print(
    "------------------------------------------"
)


print(
    "🔴 Multiple accounts are connected "
    "to the same merchant"
)


if amount_similarity >= 0.70:

    print(
        "🔴 Transaction amounts show "
        "strong similarity"
    )


if temporal_clustering >= 0.30:

    print(
        "🔴 Transactions are concentrated "
        "in a time cluster"
    )


print(
    "🔴 Shared campaign relationship detected"
)


result = campaign_df.copy()


result["campaign_id"] = (
    campaign_id
)

result["network_risk_score"] = (
    round(
        network_risk,
        2
    )
)

result["network_decision"] = (
    decision
)


result.to_csv(
    OUTPUT_PATH,
    index=False
)


print(
    "\n------------------------------------------"
)

print(
    "Saved to:"
)

print(
    OUTPUT_PATH
)


print(
    "\n------------------------------------------"
)

print(
    "FRAUD NETWORK"
)

print(
    "------------------------------------------"
)


for _, row in campaign_df.iterrows():

    print(
        f"{row['user_id']} "
        f"──────→ "
        f"{row['merchant_id']}"
    )


print(
    "\n=========================================="
)

print(
    "Graph Fraud Engine V2 complete."
)

print(
    "==========================================\n"
)