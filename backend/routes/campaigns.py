from fastapi import APIRouter, HTTPException

import pandas as pd

from utils.config import (
    CAMPAIGN_DATA_PATH
)


router = APIRouter(
    prefix="/api/campaigns",
    tags=["Campaign Detection"]
)


@router.get("/status")
def campaign_status():

    return {
        "status": "online",
        "service": "AegisPay Graph Campaign Engine"
    }


@router.get("/")
def get_campaigns(
    limit: int = 50
):

    try:

        df = pd.read_csv(
            CAMPAIGN_DATA_PATH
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
            "campaigns": records
        }

    except FileNotFoundError:

        return {
            "count": 0,
            "campaigns": []
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )