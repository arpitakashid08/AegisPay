from typing import Optional

from pydantic import BaseModel, Field


class TransactionRequest(BaseModel):

    transaction_id: Optional[str] = None
    user_id: Optional[str] = None
    merchant_id: Optional[str] = None

    amount: float = Field(gt=0)

    merchant_category: str = "general"

    account_age_days: int = Field(default=365, ge=0)
    device_age_days: int = Field(default=180, ge=0)

    location: str = "Mumbai"

    location_changed: int = Field(default=0, ge=0, le=1)
    new_beneficiary: int = Field(default=0, ge=0, le=1)

    transactions_last_10min: int = Field(default=0, ge=0)
    transactions_last_24h: int = Field(default=0, ge=0)

    failed_auth_attempts: int = Field(default=0, ge=0)

    hour: int = Field(default=12, ge=0, le=23)
    day_of_week: int = Field(default=0, ge=0, le=6)

    avg_user_transaction: float = Field(
        default=5000,
        gt=0
    )

    user_transaction_std: float = Field(
        default=2000,
        gt=0
    )

    merchant_risk_score: float = Field(
        default=0.2,
        ge=0,
        le=1
    )


class AttackRequest(BaseModel):

    attack_type: str

    user_id: Optional[str] = None

    amount: Optional[float] = Field(
        default=None,
        gt=0
    )