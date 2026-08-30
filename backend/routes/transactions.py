from fastapi import APIRouter, HTTPException

import pandas as pd

from utils.config import (
    RISK_DATA_PATH
)

from schemas.transaction import (
    TransactionRequest
)

from services.fraud_service import (
    fraud_service
)


router = APIRouter(
    prefix="/api/transactions",
    tags=["Transactions"]
)


@router.get("/status")
def transaction_status():

    return {
        "status": "online",
        "service": "AegisPay Transaction Engine"
    }


@router.get("/")
def get_transactions(
    limit: int = 50
):

    try:

        df = pd.read_csv(
            RISK_DATA_PATH
        )

        limit = min(
            max(limit, 1),
            500
        )

        records = (
            df
            .head(limit)
            .fillna("")
            .to_dict(
                orient="records"
            )
        )

        return {
            "count": len(records),
            "transactions": records
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.post("/analyze")
def analyze_transaction(
    transaction: TransactionRequest
):

    try:

        result = (
            fraud_service.analyze(
                transaction.model_dump()
            )
        )

        return result

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )