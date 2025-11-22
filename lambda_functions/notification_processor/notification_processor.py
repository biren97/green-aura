"""Notification processor Lambda handler"""
import os
import json
from logger import StructuredLogger
from response import LambdaResponse
from sns_service import SNSService
from dynamodb_service import DynamoDBService

logger = StructuredLogger(__name__)


def lambda_handler(event, context):
    """Process and send notifications handler"""
    try:
        logger.info(
            "Notification processor invoked",
            metadata={
                "request_id": context.request_id,
                "event": event
            }
        )

        # Parse notification data
        notification_data = json.loads(event.get("body", "{}"))

        required_fields = ["user_id", "title", "message", "topic_arn"]
        if not all(field in notification_data for field in required_fields):
            return LambdaResponse.error(
                message="Missing required fields",
                error_code="MISSING_FIELDS",
                status_code=400
            )

        # Store notification in DynamoDB
        notifications_table = os.environ.get("NOTIFICATIONS_TABLE", "notifications")
        dynamodb_service = DynamoDBService(notifications_table)

        notification_item = {
            "notification_id": context.request_id,
            "user_id": notification_data["user_id"],
            "title": notification_data["title"],
            "message": notification_data["message"],
            "status": "pending",
            "created_at": str(__import__("datetime").datetime.utcnow())
        }

        dynamodb_service.put_item(notification_item)
        logger.info("Notification stored", metadata={"notification_id": context.request_id})

        # Publish to SNS
        sns_service = SNSService()
        message_id = sns_service.publish_message(
            topic_arn=notification_data["topic_arn"],
            subject=notification_data["title"],
            message=notification_data["message"]
        )

        logger.info(
            "Notification published to SNS",
            metadata={"message_id": message_id}
        )

        # Update notification status
        dynamodb_service.update_item(
            key={"notification_id": context.request_id},
            update_expression="SET #s = :status, #m = :message_id",
            expression_attribute_values={
                ":status": "sent",
                ":message_id": message_id
            }
        )

        return LambdaResponse.success({
            "notification_id": context.request_id,
            "message_id": message_id,
            "message": "Notification processed successfully"
        })

    except Exception as e:
        logger.error("Notification processing failed", error=e)
        return LambdaResponse.error(
            message="Failed to process notification",
            error_code="PROCESSING_ERROR",
            status_code=500
        )
