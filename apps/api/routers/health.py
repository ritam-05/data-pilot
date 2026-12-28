import logging
from fastapi import APIRouter
from pydantic import BaseModel
from packages.shared.spark_manager import SparkManager

router = APIRouter(prefix="/health", tags=["System"])
logger = logging.getLogger(__name__)

class HealthResponse(BaseModel):
    status: str
    environment: str
    spark_status: str

@router.get("/", response_model=HealthResponse)
async def check_health() -> HealthResponse:
    """
    Validates API operational status and confirms connection 
    to the distributed PySpark engine.
    """
    try:
        # Request the singleton instance to verify JVM status
        spark = SparkManager().get_session()
        spark_status = "connected" if spark else "disconnected"
    except Exception as e:
        logger.error(f"Spark connection failed during health check: {e}")
        spark_status = f"error: {str(e)}"

    return HealthResponse(
        status="ok",
        environment="development",
        spark_status=spark_status
    )
