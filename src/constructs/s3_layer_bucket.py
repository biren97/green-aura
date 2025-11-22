"""
S3 Layer Bucket Construct
S3 bucket for storing and managing Lambda layer code
"""
from aws_cdk import (
    aws_s3 as s3,
    RemovalPolicy,
    Duration,
)
from constructs import Construct
from typing import Optional


class S3LayerBucket(Construct):
    """S3 bucket for Lambda layer storage"""

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        bucket_name: str,
        removal_policy: RemovalPolicy = RemovalPolicy.DESTROY,
        versioned: bool = True,
        block_public_access: bool = True,
        **kwargs
    ):
        super().__init__(scope, construct_id)

        # Create bucket
        self.bucket = s3.Bucket(
            self,
            "Bucket",
            bucket_name=bucket_name,
            removal_policy=removal_policy,
            versioned=versioned,
            block_public_access=s3.BlockPublicAccess(
                block_public_acls=block_public_access,
                block_public_policy=block_public_access,
                ignore_public_acls=block_public_access,
                restrict_public_buckets=block_public_access
            ) if block_public_access else None,
            **kwargs
        )

    def grant_read(self, grantable) -> None:
        """Grant read permissions"""
        self.bucket.grant_read(grantable)

    def grant_write(self, grantable) -> None:
        """Grant write permissions"""
        self.bucket.grant_write(grantable)

    def grant_read_write(self, grantable) -> None:
        """Grant read/write permissions"""
        self.bucket.grant_read_write(grantable)

    @property
    def bucket_arn(self) -> str:
        """Get bucket ARN"""
        return self.bucket.bucket_arn

    @property
    def bucket_name_prop(self) -> str:
        """Get bucket name"""
        return self.bucket.bucket_name
