from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError

from daurcomm_api.db import check_database_connection

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/live", summary="Check whether the API process is alive")
async def liveness() -> dict[str, str]:
    return {"status": "alive", "service": "daurcomm-api"}


@router.get("/ready", summary="Check whether the API can serve requests")
async def readiness() -> dict[str, str]:
    try:
        await check_database_connection()
    except (SQLAlchemyError, OSError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is not ready",
        ) from exc

    return {"status": "ready", "service": "daurcomm-api"}
