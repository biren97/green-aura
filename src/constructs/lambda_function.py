"""
Lambda Function Construct
Reusable Lambda function construct with common patterns
"""
from aws_cdk import (
    aws_lambda as lambda_,
    aws_iam as iam,
    Duration,
    CfnOutput,
)
from constructs import Construct
from typing import List, Optional, Dict, Any
import os


class LambdaFunction(Construct):
    """Reusable Lambda function construct"""

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        function_name: str,
        handler: str,
        code_path: str,
        runtime: lambda_.Runtime = lambda_.Runtime.PYTHON_3_11,
        timeout: Duration = Duration.seconds(60),
        memory_size: int = 256,
        layers: Optional[List[lambda_.LayerVersion]] = None,
        environment: Optional[Dict[str, str]] = None,
        enable_xray: bool = False,
        description: str = "",
        **kwargs
    ):
        super().__init__(scope, construct_id)

        env_vars = environment or {}

        # Create Lambda function
        self.function = lambda_.Function(
            self,
            "Function",
            function_name=function_name,
            runtime=runtime,
            code=lambda_.Code.from_asset(code_path),
            handler=handler,
            timeout=timeout,
            memory_size=memory_size,
            layers=layers or [],
            environment=env_vars,
            description=description or f"Function: {function_name}",
            tracing=lambda_.Tracing.ACTIVE if enable_xray else lambda_.Tracing.DISABLED,
            **kwargs
        )

    def add_layer(self, layer: lambda_.LayerVersion) -> None:
        """Add layer to function"""
        self.function.add_layers(layer)

    def add_environment_variable(self, key: str, value: str) -> None:
        """Add environment variable"""
        self.function.add_environment(key, value)

    def grant_invoke(self, grantable) -> None:
        """Grant invoke permission"""
        self.function.grant_invoke(grantable)

    @property
    def function_arn(self) -> str:
        """Get function ARN"""
        return self.function.function_arn

    @property
    def function_name_prop(self) -> str:
        """Get function name"""
        return self.function.function_name

    @property
    def role(self) -> iam.IRole:
        """Get function execution role"""
        return self.function.role
