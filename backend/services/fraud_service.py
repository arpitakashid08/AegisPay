import uuid

from services.ml_service import (
    ml_service
)

from services.graph_service import (
    graph_service
)


class FraudService:

    def behavior_score(
        self,
        data: dict
    ):

        score = 0

        amount = float(
            data.get(
                "amount",
                5000
            )
        )

        avg = float(
            data.get(
                "avg_user_transaction",
                5000
            )
        )

        std = float(
            data.get(
                "user_transaction_std",
                2000
            )
        )

        std = max(
            std,
            1
        )

        deviation = (
            abs(
                amount - avg
            )
            / std
        )

        score += min(
            deviation * 10,
            35
        )

        score += min(
            data.get(
                "transactions_last_10min",
                0
            )
            * 4,
            20
        )

        score += min(
            data.get(
                "transactions_last_24h",
                0
            )
            * 0.5,
            10
        )

        score += (
            data.get(
                "failed_auth_attempts",
                0
            )
            * 4
        )

        if data.get(
            "new_beneficiary",
            0
        ):

            score += 10

        if data.get(
            "location_changed",
            0
        ):

            score += 10

        if (
            data.get(
                "device_age_days",
                180
            )
            < 30
        ):

            score += 10

        return round(
            min(score, 100),
            2
        )

    def decision(
        self,
        risk
    ):

        if risk >= 75:

            return "BLOCK"

        if risk >= 45:

            return "REVIEW"

        return "ALLOW"

    def risk_level(
        self,
        risk
    ):

        if risk >= 75:

            return "CRITICAL"

        if risk >= 45:

            return "HIGH"

        if risk >= 25:

            return "MEDIUM"

        return "LOW"

    def explanation(
        self,
        data,
        fraud,
        anomaly,
        behavior,
        graph_reasons
    ):

        reasons = []

        if fraud >= 75:

            reasons.append(
                "High probability of known fraud pattern"
            )

        if anomaly >= 60:

            reasons.append(
                "Transaction is highly anomalous"
            )

        if behavior >= 50:

            reasons.append(
                "Transaction deviates significantly from user behavior"
            )

        amount = data.get(
            "amount",
            0
        )

        avg = data.get(
            "avg_user_transaction",
            0
        )

        if avg > 0 and amount > avg * 2:

            reasons.append(
                "Transaction amount is far above user's normal behavior"
            )

        if data.get(
            "location_changed",
            0
        ):

            reasons.append(
                "Unusual location change detected"
            )

        if data.get(
            "new_beneficiary",
            0
        ):

            reasons.append(
                "New beneficiary detected"
            )

        if data.get(
            "device_age_days",
            180
        ) < 30:

            reasons.append(
                "Recently registered device detected"
            )

        reasons.extend(
            graph_reasons
        )

        if not reasons:

            reasons.append(
                "No significant fraud indicators detected"
            )

        return reasons

    def analyze(
        self,
        data: dict
    ):

        transaction_id = (
            data.get(
                "transaction_id"
            )
            or
            f"API_{uuid.uuid4().hex[:10].upper()}"
        )
        fraud = (
            ml_service
            .fraud_probability(
                data
            )
        )

        anomaly = (
            ml_service
            .anomaly_score(
                data
            )
        )
        behavior = (
            self.behavior_score(
                data
            )
        )
        graph_result = (
            graph_service
            .calculate_graph_risk(
                data
            )
        )

        graph_risk = (
            graph_result[
                "graph_risk"
            ]
        )

        risk = (

            fraud * 0.45

            +

            anomaly * 0.20

            +

            behavior * 0.20

            +

            graph_risk * 0.15
        )

        risk = round(
            min(
                max(
                    risk,
                    0
                ),
                100
            ),
            2
        )

        decision = (
            self.decision(
                risk
            )
        )

        level = (
            self.risk_level(
                risk
            )
        )

        reasons = (
            self.explanation(
                data,
                fraud,
                anomaly,
                behavior,
                graph_result[
                    "reasons"
                ]
            )
        )

        return {

            "transaction_id":
                transaction_id,

            "fraud_probability":
                round(
                    fraud,
                    2
                ),

            "anomaly_score":
                round(
                    anomaly,
                    2
                ),

            "behavior_score":
                behavior,

            "graph_risk":
                graph_risk,

            "risk_score":
                risk,

            "risk_level":
                level,

            "decision":
                decision,

            "explanation":
                reasons,

            "details": {

                "user_id":
                    data.get(
                        "user_id"
                    ),

                "merchant_id":
                    data.get(
                        "merchant_id"
                    ),

                "amount":
                    data.get(
                        "amount"
                    ),

                "merchant_risk_score":
                    data.get(
                        "merchant_risk_score"
                    ),

                "transactions_last_10min":
                    data.get(
                        "transactions_last_10min"
                    ),

                "transactions_last_24h":
                    data.get(
                        "transactions_last_24h"
                    )
            }
        }


fraud_service = FraudService()