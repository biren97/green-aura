"""Create user Lambda handler"""
import os
import json
import boto3
from logger import StructuredLogger
from validator import DataValidator
from response import LambdaResponse
from dynamodb_service import DynamoDBService
from cognito_service import CognitoService

logger = StructuredLogger(__name__)


def lambda_handler(event, context):
    """Create new user handler"""
    try:
        logger.info(
            "Create user invoked",
            metadata={
                "request_id": context.request_id,
                "body": event.get("body", {})
            }
        )

        # Parse request body
        body = json.loads(event.get("body", "{}"))

        # Validate required fields
        required_fields = ["email", "username", "password"]
        if not DataValidator.validate_required_fields(body, required_fields):
            return LambdaResponse.error(
                message="Missing required fields: email, username, password",
                error_code="MISSING_FIELDS",
                status_code=400
            )

        # Validate email format
        if not DataValidator.validate_email(body["email"]):
            return LambdaResponse.error(
                message="Invalid email format",
                error_code="INVALID_EMAIL",
                status_code=400
            )

        # Validate password strength
        if not DataValidator.validate_string_length(body["password"], min_length=8):
            return LambdaResponse.error(
                message="Password must be at least 8 characters long",
                error_code="WEAK_PASSWORD",
                status_code=400
            )

        # Create user in DynamoDB
        dynamodb_service = DynamoDBService(os.environ.get("USERS_TABLE", "users"))
        user_item = {
            "user_id": context.request_id,
            "email": body["email"],
            "username": body["username"],
            "created_at": str(__import__("datetime").datetime.utcnow())
        }

        dynamodb_service.put_item(user_item)
        logger.info("User created in DynamoDB", metadata={"user_id": context.request_id})

        return LambdaResponse.success({
            "user_id": context.request_id,
            "message": "User created successfully"
        }, status_code=201)

    except Exception as e:
        logger.error("Create user failed", error=e)
        return LambdaResponse.error(
            message="Failed to create user",
            error_code="CREATION_ERROR",
            status_code=500
        )
