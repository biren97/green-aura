"""Cognito utilities module for Lambda layers"""
from typing import Any, Dict, Optional
import boto3
from botocore.exceptions import ClientError


class CognitoService:
    """Cognito service wrapper"""

    def __init__(self, user_pool_id: str, client_id: str, region: str = 'us-east-1'):
        self.user_pool_id = user_pool_id
        self.client_id = client_id
        self.cognito_client = boto3.client('cognito-idp', region_name=region)

    def authenticate(self, username: str, password: str) -> Dict[str, Any]:
        """Authenticate user"""
        try:
            response = self.cognito_client.initiate_auth(
                ClientId=self.client_id,
                AuthFlow='USER_PASSWORD_AUTH',
                AuthParameters={
                    'USERNAME': username,
                    'PASSWORD': password
                }
            )
            return response.get('AuthenticationResult', {})
        except ClientError as e:
            raise Exception(f"Authentication error: {str(e)}")

    def get_user(self, access_token: str) -> Dict[str, Any]:
        """Get user information"""
        try:
            response = self.cognito_client.get_user(AccessToken=access_token)
            return response
        except ClientError as e:
            raise Exception(f"Error getting user: {str(e)}")

    def update_user_attributes(self, access_token: str, attributes: Dict[str, str]) -> bool:
        """Update user attributes"""
        try:
            user_attributes = [
                {'Name': k, 'Value': v} for k, v in attributes.items()
            ]
            self.cognito_client.update_user_attributes(
                AccessToken=access_token,
                UserAttributes=user_attributes
            )
            return True
        except ClientError as e:
            raise Exception(f"Error updating user attributes: {str(e)}")
