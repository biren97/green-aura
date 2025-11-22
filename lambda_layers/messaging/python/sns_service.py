"""SNS utilities module for Lambda layers"""
from typing import Any, Dict, Optional
import boto3
from botocore.exceptions import ClientError


class SNSService:
    """SNS service wrapper"""

    def __init__(self, region: str = 'us-east-1'):
        self.sns_client = boto3.client('sns', region_name=region)

    def publish_message(
        self,
        topic_arn: str,
        message: str,
        subject: Optional[str] = None,
        message_attributes: Optional[Dict[str, Any]] = None
    ) -> str:
        """Publish message to SNS topic"""
        try:
            params = {
                'TopicArn': topic_arn,
                'Message': message
            }

            if subject:
                params['Subject'] = subject

            if message_attributes:
                params['MessageAttributes'] = message_attributes

            response = self.sns_client.publish(**params)
            return response.get('MessageId', '')
        except ClientError as e:
            raise Exception(f"Error publishing message: {str(e)}")

    def publish_to_phone(self, phone_number: str, message: str) -> str:
        """Publish SMS message"""
        try:
            response = self.sns_client.publish(
                PhoneNumber=phone_number,
                Message=message
            )
            return response.get('MessageId', '')
        except ClientError as e:
            raise Exception(f"Error sending SMS: {str(e)}")
