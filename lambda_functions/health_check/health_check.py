"""Health check Lambda handler"""
import os
import json
from logger import StructuredLogger
from response import LambdaResponse

logger = StructuredLogger(__name__)


def lambda_handler(event, context):
    """Health check endpoint"""
    try:
        logger.info(
            "Health check invoked",
            metadata={
                "request_id": context.request_id,
                "function": context.function_name
            }
        )

        return LambdaResponse.success({
            "status": "healthy",
            "environment": os.environ.get("ENVIRONMENT", "unknown"),
            "function": context.function_name,
            "timestamp": str(__import__("datetime").datetime.utcnow())
        })

    except Exception as e:
        logger.error("Health check failed", error=e)
        return LambdaResponse.error(
            message="Health check failed",
            error_code="HEALTH_CHECK_ERROR",
            status_code=500
        )
