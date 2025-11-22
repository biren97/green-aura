"""
Database Stack
Manages DynamoDB tables for application
"""
from aws_cdk import RemovalPolicy
from src.constructs.base_stack import BaseStack
from src.constructs.dynamodb import DynamoDBTable
from src.config.environment import EnvironmentConfig
from constructs import Construct


class DatabaseStack(BaseStack):
    """Stack for managing DynamoDB tables"""

    def __init__(self, scope: Construct, config: EnvironmentConfig, **kwargs):
        super().__init__(
            scope,
            "DatabaseStack",
            config,
            description="Stack for DynamoDB tables and database resources",
            **kwargs
        )

        # Users table
        self.users_table = DynamoDBTable(
            self,
            "UsersTable",
            table_name=self.get_stack_name("users"),
            partition_key="user_id",
            removal_policy=self.remove_policy_to_destroy(),
            ttl_attribute="expires_at",
            point_in_time_recovery=True if config.stage.value == "prod" else False,
            gsi_configs=[
                {
                    "index_name": "EmailIndex",
                    "partition_key": "email",
                    "projection_type": "ALL"
                }
            ]
        )

        self.export_value("UsersTableName", self.users_table.table_name_prop)
        self.export_value("UsersTableArn", self.users_table.table_arn)

        # Notifications table
        self.notifications_table = DynamoDBTable(
            self,
            "NotificationsTable",
            table_name=self.get_stack_name("notifications"),
            partition_key="notification_id",
            sort_key="created_at",
            removal_policy=self.remove_policy_to_destroy(),
            ttl_attribute="expires_at",
            gsi_configs=[
                {
                    "index_name": "UserIdIndex",
                    "partition_key": "user_id",
                    "sort_key": "created_at",
                    "projection_type": "ALL"
                },
                {
                    "index_name": "StatusIndex",
                    "partition_key": "status",
                    "sort_key": "created_at",
                    "projection_type": "ALL"
                }
            ]
        )

        self.export_value("NotificationsTableName", self.notifications_table.table_name_prop)
        self.export_value("NotificationsTableArn", self.notifications_table.table_arn)

        # Audit logs table
        self.audit_logs_table = DynamoDBTable(
            self,
            "AuditLogsTable",
            table_name=self.get_stack_name("audit-logs"),
            partition_key="resource_id",
            sort_key="timestamp",
            removal_policy=self.remove_policy_to_destroy(),
            ttl_attribute="expires_at"
        )

        self.export_value("AuditLogsTableName", self.audit_logs_table.table_name_prop)
        self.export_value("AuditLogsTableArn", self.audit_logs_table.table_arn)
