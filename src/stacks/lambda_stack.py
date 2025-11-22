"""
Lambda Stack
Manages Lambda functions and permissions
"""
import os
from aws_cdk import (
    aws_lambda as lambda_,
    aws_iam as iam,
    Duration,
)
from src.constructs.base_stack import BaseStack
from src.constructs.lambda_function import LambdaFunction
from src.config.environment import EnvironmentConfig
from src.config.permissions import (
    DynamoDBPermissionSet,
    S3PermissionSet,
    CognitoPermissionSet,
    SNSPermissionSet,
    CloudWatchPermissionSet,
    XRayPermissionSet,
    PermissionManager
)
from constructs import Construct


class LambdaStack(BaseStack):
    """Stack for managing Lambda functions"""

    def __init__(
        self,
        scope: Construct,
        config: EnvironmentConfig,
        layers: dict,
        users_table_arn: str,
        notifications_table_arn: str,
        audit_logs_table_arn: str,
        user_pool_arn: str,
        app_client_id: str,
        notifications_topic_arn: str,
        user_events_topic_arn: str,
        alerts_topic_arn: str,
        layers_bucket_arn: str,
        **kwargs
    ):
        super().__init__(
            scope,
            "LambdaStack",
            config,
            description="Stack for Lambda functions and permissions",
            **kwargs
        )

        self.layers = layers
        self.permission_manager = PermissionManager()
        self._setup_permissions(
            users_table_arn,
            notifications_table_arn,
            audit_logs_table_arn,
            user_pool_arn,
            notifications_topic_arn,
            user_events_topic_arn,
            alerts_topic_arn,
            layers_bucket_arn
        )

        # Create Lambda functions
        self._create_lambda_functions(app_client_id)

    def _setup_permissions(
        self,
        users_table_arn: str,
        notifications_table_arn: str,
        audit_logs_table_arn: str,
        user_pool_arn: str,
        notifications_topic_arn: str,
        user_events_topic_arn: str,
        alerts_topic_arn: str,
        layers_bucket_arn: str
    ) -> None:
        """Setup all permissions"""
        # DynamoDB permissions
        table_arns = [users_table_arn, notifications_table_arn, audit_logs_table_arn]
        dynamodb_perms = DynamoDBPermissionSet(table_arns)
        self.permission_manager.register_permission_set(dynamodb_perms)

        # S3 permissions for layers
        s3_perms = S3PermissionSet([layers_bucket_arn])
        self.permission_manager.register_permission_set(s3_perms)

        # Cognito permissions
        cognito_perms = CognitoPermissionSet(user_pool_arn)
        self.permission_manager.register_permission_set(cognito_perms)

        # SNS permissions
        topic_arns = [notifications_topic_arn, user_events_topic_arn, alerts_topic_arn]
        sns_perms = SNSPermissionSet(topic_arns)
        self.permission_manager.register_permission_set(sns_perms)

        # CloudWatch permissions
        cloudwatch_perms = CloudWatchPermissionSet()
        self.permission_manager.register_permission_set(cloudwatch_perms)

        # X-Ray permissions (if enabled)
        if self.config.enable_xray:
            xray_perms = XRayPermissionSet()
            self.permission_manager.register_permission_set(xray_perms)

    def _create_lambda_functions(self, app_client_id: str) -> None:
        """Create Lambda functions"""
        # Health check function
        self._create_health_check_function()

        # User management functions
        self._create_user_functions(app_client_id)

        # Notification functions
        self._create_notification_functions()

    def _create_health_check_function(self) -> None:
        """Create health check Lambda function"""
        env_vars = {
            "ENVIRONMENT": self.config.stage.value,
            "LOG_LEVEL": "INFO"
        }

        health_lambda = LambdaFunction(
            self,
            "HealthCheckFunction",
            function_name=self.get_stack_name("health-check"),
            handler="health_check.lambda_handler",
            code_path="lambda_functions/health_check",
            timeout=self.get_lambda_timeout(),
            memory_size=self.get_lambda_memory(),
            layers=list(self.layers.values()),
            environment=env_vars,
            enable_xray=self.config.enable_xray,
            description="Health check endpoint"
        )

        # Apply permissions
        for perm in self.permission_manager.get_all_permissions():
            self._apply_permission(health_lambda.role, perm)

        self.export_value("HealthCheckFunctionArn", health_lambda.function_arn)
        self.export_value("HealthCheckFunctionName", health_lambda.function_name_prop)

    def _create_user_functions(self, app_client_id: str) -> None:
        """Create user management Lambda functions"""
        env_vars = {
            "ENVIRONMENT": self.config.stage.value,
            "APP_CLIENT_ID": app_client_id,
            "LOG_LEVEL": "INFO"
        }

        # Create user function
        create_user_lambda = LambdaFunction(
            self,
            "CreateUserFunction",
            function_name=self.get_stack_name("create-user"),
            handler="create_user.lambda_handler",
            code_path="lambda_functions/create_user",
            timeout=self.get_lambda_timeout(),
            memory_size=self.get_lambda_memory(),
            layers=list(self.layers.values()),
            environment=env_vars,
            enable_xray=self.config.enable_xray,
            description="Create new user"
        )

        for perm in self.permission_manager.get_all_permissions():
            self._apply_permission(create_user_lambda.role, perm)

        self.export_value("CreateUserFunctionArn", create_user_lambda.function_arn)

    def _create_notification_functions(self) -> None:
        """Create notification Lambda functions"""
        env_vars = {
            "ENVIRONMENT": self.config.stage.value,
            "LOG_LEVEL": "INFO"
        }

        # Notification processor function
        notification_lambda = LambdaFunction(
            self,
            "NotificationProcessorFunction",
            function_name=self.get_stack_name("notification-processor"),
            handler="notification_processor.lambda_handler",
            code_path="lambda_functions/notification_processor",
            timeout=self.get_lambda_timeout(),
            memory_size=self.get_lambda_memory(),
            layers=list(self.layers.values()),
            environment=env_vars,
            enable_xray=self.config.enable_xray,
            description="Process and send notifications"
        )

        for perm in self.permission_manager.get_all_permissions():
            self._apply_permission(notification_lambda.role, perm)

        self.export_value("NotificationProcessorFunctionArn", notification_lambda.function_arn)

    def _apply_permission(self, role: iam.IRole, permission) -> None:
        """Apply a permission to a role"""
        if permission.conditions:
            role.add_to_policy(iam.PolicyStatement(
                actions=[permission.action],
                resources=[permission.resource],
                effect=iam.Effect.ALLOW,
                conditions=permission.conditions
            ))
        else:
            role.add_to_policy(iam.PolicyStatement(
                actions=[permission.action],
                resources=[permission.resource],
                effect=iam.Effect.ALLOW
            ))
