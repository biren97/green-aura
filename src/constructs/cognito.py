"""
Cognito Construct
Reusable Cognito user pool construct for authentication
"""
from aws_cdk import (
    aws_cognito as cognito,
    Duration,
    RemovalPolicy,
)
from constructs import Construct
from typing import Optional, List


class CognitoUserPool(Construct):
    """Reusable Cognito user pool construct"""

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        user_pool_name: str,
        removal_policy: RemovalPolicy = RemovalPolicy.DESTROY,
        mfa: cognito.Mfa = cognito.Mfa.OFF,
        account_recovery: Optional[cognito.AccountRecovery] = None,
        **kwargs
    ):
        super().__init__(scope, construct_id)

        # Create user pool
        self.user_pool = cognito.UserPool(
            self,
            "UserPool",
            user_pool_name=user_pool_name,
            self_sign_up_enabled=True,
            removal_policy=removal_policy,
            mfa=mfa,
            account_recovery=account_recovery or cognito.AccountRecovery.EMAIL_ONLY,
            auto_verify=False,
            **kwargs
        )

        # Add password policy
        self.user_pool.add_domain(
            "CognitoDomain",
            cognito_domain=cognito.CognitoDomainOptions(
                domain_prefix=construct_id.lower()
            )
        )

    def add_user_pool_client(
        self,
        client_name: str,
        generate_secret: bool = False,
        auth_flows: Optional[cognito.AuthFlow] = None,
        **kwargs
    ) -> cognito.UserPoolClient:
        """Add user pool client"""
        return self.user_pool.add_client(
            client_name,
            generate_secret=generate_secret,
            auth_flows=auth_flows or cognito.AuthFlow(user_password=True),
            **kwargs
        )

    def grant_read(self, grantable) -> None:
        """Grant read permissions"""
        self.user_pool.grant_read(grantable)

    def grant_write(self, grantable) -> None:
        """Grant write permissions"""
        self.user_pool.grant_write(grantable)

    @property
    def user_pool_arn(self) -> str:
        """Get user pool ARN"""
        return self.user_pool.user_pool_arn

    @property
    def user_pool_id_prop(self) -> str:
        """Get user pool ID"""
        return self.user_pool.user_pool_id
