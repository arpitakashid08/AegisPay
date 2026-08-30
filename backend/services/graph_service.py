import math
import pandas as pd
import networkx as nx

from utils.config import (
    TRANSACTIONS_PATH
)

from utils.logger import logger


class GraphService:

    def __init__(self):

        self.graph = nx.Graph()

        try:

            self.df = pd.read_csv(
                TRANSACTIONS_PATH
            )

            self.build_graph()

        except Exception as e:

            logger.warning(
                f"Graph data could not be loaded: {e}"
            )

            self.df = pd.DataFrame()

    def build_graph(self):

        if self.df.empty:
            return

        for _, row in self.df.iterrows():

            user = str(
                row["user_id"]
            )

            merchant = str(
                row["merchant_id"]
            )

            self.graph.add_node(
                user,
                node_type="user"
            )

            self.graph.add_node(
                merchant,
                node_type="merchant"
            )

            self.graph.add_edge(
                user,
                merchant
            )

    def calculate_graph_risk(
        self,
        data: dict
    ):

        user_id = data.get(
            "user_id"
        )

        merchant_id = data.get(
            "merchant_id"
        )

        risk = 0

        reasons = []

        if merchant_id:

            connected_users = 0

            if (
                merchant_id
                in self.graph
            ):

                connected_users = sum(
                    1
                    for n in self.graph.neighbors(
                        merchant_id
                    )
                    if self.graph.nodes[n]
                    .get("node_type")
                    == "user"
                )

            if connected_users >= 5:

                risk += 30

                reasons.append(
                    "Merchant is connected to multiple accounts"
                )

            elif connected_users >= 3:

                risk += 15

                reasons.append(
                    "Merchant has multiple account connections"
                )

        amount = float(
            data.get(
                "amount",
                0
            )
        )

        if not self.df.empty:

            merchant_rows = (
                self.df[
                    self.df[
                        "merchant_id"
                    ].astype(str)
                    ==
                    str(merchant_id)
                ]
            )

            if len(merchant_rows) >= 3:

                mean_amount = (
                    merchant_rows[
                        "amount"
                    ].mean()
                )

                if mean_amount > 0:

                    difference = abs(
                        amount -
                        mean_amount
                    ) / mean_amount

                    if difference < 0.15:

                        risk += 25

                        reasons.append(
                            "Transaction amount resembles merchant network activity"
                        )

        velocity = data.get(
            "transactions_last_10min",
            0
        )

        if velocity >= 10:

            risk += 20

            reasons.append(
                "High transaction velocity detected"
            )

        elif velocity >= 5:

            risk += 10

        if data.get(
            "location_changed",
            0
        ):

            risk += 10

            reasons.append(
                "Location change detected"
            )

        return {
            "graph_risk": round(
                min(risk, 100),
                2
            ),
            "reasons": reasons
        }


graph_service = GraphService()