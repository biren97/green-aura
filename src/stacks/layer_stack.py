"""
Layer Stack
Manages Lambda layers and S3 bucket for layer storage
"""
from aws_cdk import aws_s3 as s3
from src.constructs.base_stack import BaseStack
from src.constructs.lambda_layer import LambdaLayer
from src.constructs.s3_layer_bucket import S3LayerBucket
from src.config.environment import EnvironmentConfig
from src.config.layers import LayerRegistry
from constructs import Construct


class LayerStack(BaseStack):
    """Stack for managing Lambda layers"""

    def __init__(self, scope: Construct, config: EnvironmentConfig, **kwargs):
        super().__init__(
            scope,
            "LayerStack",
            config,
            description="Stack for Lambda layers and shared code",
            **kwargs
        )

        # Create S3 bucket for layers
        self.layers_bucket = S3LayerBucket(
            self,
            "LayersBucket",
            bucket_name=self.get_stack_name("layers-bucket"),
            removal_policy=self.remove_policy_to_destroy()
        )

        # Export bucket info
        self.export_value("LayersBucketName", self.layers_bucket.bucket_name_prop)
        self.export_value("LayersBucketArn", self.layers_bucket.bucket_arn)

        # Create Lambda layers
        self.layers = {}

        # Shared libs layer
        shared_libs_layer = LambdaLayer(
            self,
            "SharedLibsLayer",
            layer_name="shared-libs",
            layer_code_path="lambda_layers/shared_libs",
            description="Shared utility libraries (logging, validation, response handling)"
        )
        self.layers["shared-libs"] = shared_libs_layer.layer_version
        self.export_value("SharedLibsLayerArn", shared_libs_layer.layer_arn)

        # Database layer
        database_layer = LambdaLayer(
            self,
            "DatabaseLayer",
            layer_name="database",
            layer_code_path="lambda_layers/database",
            description="Database utilities for DynamoDB operations"
        )
        self.layers["database"] = database_layer.layer_version
        self.export_value("DatabaseLayerArn", database_layer.layer_arn)

        # Auth layer
        auth_layer = LambdaLayer(
            self,
            "AuthLayer",
            layer_name="auth",
            layer_code_path="lambda_layers/auth",
            description="Authentication and authorization utilities"
        )
        self.layers["auth"] = auth_layer.layer_version
        self.export_value("AuthLayerArn", auth_layer.layer_arn)

        # Messaging layer
        messaging_layer = LambdaLayer(
            self,
            "MessagingLayer",
            layer_name="messaging",
            layer_code_path="lambda_layers/messaging",
            description="Messaging utilities for SNS operations"
        )
        self.layers["messaging"] = messaging_layer.layer_version
        self.export_value("MessagingLayerArn", messaging_layer.layer_arn)
