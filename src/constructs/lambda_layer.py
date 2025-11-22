"""
Lambda Layer Construct
Reusable Lambda layer construct for code sharing
"""
from aws_cdk import (
    aws_lambda as lambda_,
    aws_s3_assets as s3_assets,
)
from constructs import Construct
from typing import List, Optional
import os
from pathlib import Path


class LambdaLayer(Construct):
    """Reusable Lambda layer construct"""

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        layer_name: str,
        layer_code_path: str,
        description: str = "",
        compatible_runtimes: Optional[List[lambda_.Runtime]] = None,
        **kwargs
    ):
        super().__init__(scope, construct_id)

        if compatible_runtimes is None:
            compatible_runtimes = [lambda_.Runtime.PYTHON_3_11, lambda_.Runtime.PYTHON_3_12]

        # Create layer code asset
        code = lambda_.Code.from_asset(layer_code_path)

        # Create layer version
        self.layer = lambda_.LayerVersion(
            self,
            "Layer",
            code=code,
            compatible_runtimes=compatible_runtimes,
            description=description or f"Layer: {layer_name}",
            **kwargs
        )

    @property
    def layer_arn(self) -> str:
        """Get layer ARN"""
        return self.layer.layer_version_arn

    @property
    def layer_version(self) -> lambda_.LayerVersion:
        """Get layer version"""
        return self.layer
