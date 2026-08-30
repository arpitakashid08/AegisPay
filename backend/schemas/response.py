from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class FraudResponse(BaseModel):

    transaction_id: str

    fraud_probability: float
    anomaly_score: float
    behavior_score: float

    graph_risk: float

    risk_score: float

    risk_level: str
    decision: str

    explanation: List[str]

    details: Optional[Dict[str, Any]] = None


class StatusResponse(BaseModel):

    status: str
    service: str