from fastapi import APIRouter, HTTPException

from schemas.transaction import (
    TransactionRequest
)

from schemas.response import (
    FraudResponse,
    StatusResponse
)

from services.fraud_service import (
    fraud_service
)


router = APIRouter(
    prefix="/api/fraud",
    tags=["Fraud Detection"]
)


@router.get(
    "/status",
    response_model=StatusResponse
)
def fraud_status():

    return {
        "status": "online",
        "service": "AegisPay Fraud Engine"
    }


@router.post(
    "/analyze",
    response_model=FraudResponse
)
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