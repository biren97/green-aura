"""
Base Stack Construct
Provides common functionality for all stacks
"""
from aws_cdk import (
    Stack,
    Tags,
    RemovalPolicy,
    Duration,
    CfnOutput,
)
from constructs import Construct
from typing import Dict, Any, Optional
from src.config.environment import EnvironmentConfig


class BaseStack(Stack):
    """Base stack providing common configuration and utilities"""

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        config: EnvironmentConfig,
        description: str = "",
        **kwargs
    ):
        super().__init__(scope, construct_id, description=description, **kwargs)
        
        self.config = config
        self.construct_id = construct_id

        # Apply common tags
        self._apply_tags()

    def _apply_tags(self) -> None:
        """Apply common tags to all resources"""
        tags = {
            "Environment": self.config.stage.value,
            "Application": self.config.name,
            "ManagedBy": "CDK",
            "CreatedDate": str(__import__("datetime").date.today()),
        }

        for key, value in tags.items():
            Tags.of(self).add(key, value)

    def get_stack_name(self, suffix: str = "") -> str:
        """Generate consistent stack resource name"""
        name = f"{self.config.stack_prefix}-{self.construct_id}"
        if suffix:
            name = f"{name}-{suffix}"
        return name.replace("_", "-").lower()

    def export_value(self, key: str, value: str, description: str = "") -> CfnOutput:
        """Export stack output value"""
        return CfnOutput(
            self,
            key,
            value=value,
            description=description or key,
            export_name=f"{self.get_stack_name()}-{key}"
        )

    def remove_policy_to_destroy(self) -> RemovalPolicy:
        """Get removal policy based on environment"""
        return RemovalPolicy.DESTROY if self.config.stage.value == "dev" else RemovalPolicy.RETAIN

    def get_lambda_timeout(self) -> Duration:
        """Get Lambda timeout based on environment"""
        return Duration.seconds(self.config.lambda_timeout)

    def get_lambda_memory(self) -> int:
        """Get Lambda memory based on environment"""
        return self.config.lambda_memory
