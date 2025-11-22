"""
DynamoDB Construct
Reusable DynamoDB table construct with common patterns
"""
from aws_cdk import (
    aws_dynamodb as dynamodb,
    RemovalPolicy,
    Duration,
)
from constructs import Construct
from typing import Optional, List, Dict, Any


class DynamoDBTable(Construct):
    """Reusable DynamoDB table construct"""

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        table_name: str,
        partition_key: str,
        sort_key: Optional[str] = None,
        gsi_configs: Optional[List[Dict[str, Any]]] = None,
        billing_mode: dynamodb.BillingMode = dynamodb.BillingMode.PAY_PER_REQUEST,
        removal_policy: RemovalPolicy = RemovalPolicy.DESTROY,
        ttl_attribute: Optional[str] = None,
        point_in_time_recovery: bool = False,
        **kwargs
    ):
        super().__init__(scope, construct_id)

        # Create table
        self.table = dynamodb.Table(
            self,
            "Table",
            table_name=table_name,
            partition_key=dynamodb.Attribute(
                name=partition_key,
                type=dynamodb.AttributeType.STRING
            ),
            sort_key=dynamodb.Attribute(
                name=sort_key,
                type=dynamodb.AttributeType.STRING
            ) if sort_key else None,
            billing_mode=billing_mode,
            removal_policy=removal_policy,
            point_in_time_recovery=point_in_time_recovery,
            stream=dynamodb.StreamSpecification.NEW_AND_OLD_IMAGES,
            **kwargs
        )

        # Configure TTL if specified
        if ttl_attribute:
            self.table.add_ttl_attribute(
                attribute_name=ttl_attribute
            )

        # Add Global Secondary Indexes
        if gsi_configs:
            for gsi_config in gsi_configs:
                self._add_gsi(gsi_config)

    def _add_gsi(self, config: Dict[str, Any]) -> None:
        """Add Global Secondary Index"""
        self.table.add_global_secondary_index(
            index_name=config["index_name"],
            partition_key=dynamodb.Attribute(
                name=config["partition_key"],
                type=dynamodb.AttributeType.STRING
            ),
            sort_key=dynamodb.Attribute(
                name=config.get("sort_key"),
                type=dynamodb.AttributeType.STRING
            ) if config.get("sort_key") else None,
            projection_type=dynamodb.ProjectionType[config.get("projection_type", "ALL")]
        )

    def grant_read_write(self, grantable) -> None:
        """Grant read/write permissions"""
        self.table.grant_read_write_data(grantable)

    def grant_read(self, grantable) -> None:
        """Grant read permissions"""
        self.table.grant_read_data(grantable)

    def grant_write(self, grantable) -> None:
        """Grant write permissions"""
        self.table.grant_write_data(grantable)

    @property
    def table_arn(self) -> str:
        """Get table ARN"""
        return self.table.table_arn

    @property
    def table_name_prop(self) -> str:
        """Get table name"""
        return self.table.table_name
