"""
Auth Stack
Manages Cognito user pools and authentication
"""
from aws_cdk import RemovalPolicy
from src.constructs.base_stack import BaseStack
from src.constructs.cognito import CognitoUserPool
from src.config.environment import EnvironmentConfig
from constructs import Construct


class AuthStack(BaseStack):
    """Stack for managing Cognito authentication"""

    def __init__(self, scope: Construct, config: EnvironmentConfig, **kwargs):
        super().__init__(
            scope,
            "AuthStack",
            config,
            description="Stack for Cognito user pools and authentication",
            **kwargs
        )

        # Create user pool
        self.user_pool = CognitoUserPool(
            self,
            "UserPool",
            user_pool_name=self.get_stack_name("user-pool"),
            removal_policy=self.remove_policy_to_destroy()
        )

        # Create app client
        self.app_client = self.user_pool.add_user_pool_client(
            client_name=self.get_stack_name("app-client"),
            generate_secret=False,
            explicit_auth_flows=["USER_PASSWORD_AUTH", "ALLOW_REFRESH_TOKEN_AUTH"]
        )

        # Export values
        self.export_value("UserPoolId", self.user_pool.user_pool_id_prop)
        self.export_value("UserPoolArn", self.user_pool.user_pool_arn)
        self.export_value("AppClientId", self.app_client.user_pool_client_id)
