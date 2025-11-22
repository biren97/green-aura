"""
Permissions Management Module
Defines and manages service permissions using SOLID principles
"""
from enum import Enum
from dataclasses import dataclass
from typing import Dict, List, Optional
from abc import ABC, abstractmethod


class PermissionAction(Enum):
    """Common IAM actions for services"""
    # DynamoDB
    DYNAMODB_READ = "dynamodb:GetItem"
    DYNAMODB_WRITE = "dynamodb:PutItem"
    DYNAMODB_UPDATE = "dynamodb:UpdateItem"
    DYNAMODB_SCAN = "dynamodb:Scan"
    DYNAMODB_QUERY = "dynamodb:Query"
    DYNAMODB_DELETE = "dynamodb:DeleteItem"
    DYNAMODB_BATCH_READ = "dynamodb:BatchGetItem"
    DYNAMODB_BATCH_WRITE = "dynamodb:BatchWriteItem"

    # S3
    S3_READ = "s3:GetObject"
    S3_WRITE = "s3:PutObject"
    S3_DELETE = "s3:DeleteObject"
    S3_LIST = "s3:ListBucket"

    # Cognito
    COGNITO_READ = "cognito-idp:GetUser"
    COGNITO_WRITE = "cognito-idp:AdminUpdateUserAttributes"

    # SNS
    SNS_PUBLISH = "sns:Publish"
    SNS_SUBSCRIBE = "sns:Subscribe"

    # CloudWatch
    LOGS_WRITE = "logs:CreateLogGroup"
    LOGS_PUT_EVENTS = "logs:PutLogEvents"

    # X-Ray
    XRAY_WRITE = "xray:PutTraceSegments"
    XRAY_READ = "xray:GetTraceSummaries"


@dataclass
class Permission:
    """Represents a single permission"""
    action: str
    resource: str
    effect: str = "Allow"
    conditions: Optional[Dict] = None


class PermissionSet(ABC):
    """Abstract base class for permission sets"""

    @abstractmethod
    def get_permissions(self) -> List[Permission]:
        """Get list of permissions"""
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Name of permission set"""
        pass


class DynamoDBPermissionSet(PermissionSet):
    """DynamoDB permission set"""

    def __init__(self, table_arns: List[str]):
        self.table_arns = table_arns

    @property
    def name(self) -> str:
        return "dynamodb-permissions"

    def get_permissions(self) -> List[Permission]:
        """Get DynamoDB permissions"""
        permissions = []
        dynamodb_actions = [
            PermissionAction.DYNAMODB_READ,
            PermissionAction.DYNAMODB_WRITE,
            PermissionAction.DYNAMODB_UPDATE,
            PermissionAction.DYNAMODB_QUERY,
            PermissionAction.DYNAMODB_SCAN,
            PermissionAction.DYNAMODB_DELETE,
            PermissionAction.DYNAMODB_BATCH_READ,
            PermissionAction.DYNAMODB_BATCH_WRITE,
        ]

        for resource in self.table_arns:
            for action in dynamodb_actions:
                permissions.append(Permission(
                    action=action.value,
                    resource=resource
                ))

        return permissions


class S3PermissionSet(PermissionSet):
    """S3 permission set for Lambda layers"""

    def __init__(self, bucket_arns: List[str]):
        self.bucket_arns = bucket_arns

    @property
    def name(self) -> str:
        return "s3-permissions"

    def get_permissions(self) -> List[Permission]:
        """Get S3 permissions"""
        permissions = []

        for bucket_arn in self.bucket_arns:
            permissions.append(Permission(
                action=PermissionAction.S3_LIST.value,
                resource=bucket_arn
            ))
            permissions.append(Permission(
                action=PermissionAction.S3_READ.value,
                resource=f"{bucket_arn}/*"
            ))
            permissions.append(Permission(
                action=PermissionAction.S3_WRITE.value,
                resource=f"{bucket_arn}/*"
            ))

        return permissions


class CognitoPermissionSet(PermissionSet):
    """Cognito permission set"""

    def __init__(self, user_pool_arn: str):
        self.user_pool_arn = user_pool_arn

    @property
    def name(self) -> str:
        return "cognito-permissions"

    def get_permissions(self) -> List[Permission]:
        """Get Cognito permissions"""
        return [
            Permission(
                action=PermissionAction.COGNITO_READ.value,
                resource=self.user_pool_arn
            ),
            Permission(
                action=PermissionAction.COGNITO_WRITE.value,
                resource=self.user_pool_arn
            ),
        ]


class SNSPermissionSet(PermissionSet):
    """SNS permission set"""

    def __init__(self, topic_arns: List[str]):
        self.topic_arns = topic_arns

    @property
    def name(self) -> str:
        return "sns-permissions"

    def get_permissions(self) -> List[Permission]:
        """Get SNS permissions"""
        permissions = []

        for topic_arn in self.topic_arns:
            permissions.append(Permission(
                action=PermissionAction.SNS_PUBLISH.value,
                resource=topic_arn
            ))

        return permissions


class CloudWatchPermissionSet(PermissionSet):
    """CloudWatch Logs permission set"""

    @property
    def name(self) -> str:
        return "cloudwatch-permissions"

    def get_permissions(self) -> List[Permission]:
        """Get CloudWatch permissions"""
        return [
            Permission(
                action=PermissionAction.LOGS_WRITE.value,
                resource="arn:aws:logs:*:*:*"
            ),
            Permission(
                action=PermissionAction.LOGS_PUT_EVENTS.value,
                resource="arn:aws:logs:*:*:*"
            ),
        ]


class XRayPermissionSet(PermissionSet):
    """X-Ray permission set"""

    @property
    def name(self) -> str:
        return "xray-permissions"

    def get_permissions(self) -> List[Permission]:
        """Get X-Ray permissions"""
        return [
            Permission(
                action=PermissionAction.XRAY_WRITE.value,
                resource="*"
            ),
            Permission(
                action=PermissionAction.XRAY_READ.value,
                resource="*"
            ),
        ]


class PermissionManager:
    """Manages and applies permissions to roles"""

    def __init__(self):
        self.permission_sets: Dict[str, PermissionSet] = {}

    def register_permission_set(self, perm_set: PermissionSet) -> None:
        """Register a permission set"""
        self.permission_sets[perm_set.name] = perm_set

    def get_permission_set(self, name: str) -> Optional[PermissionSet]:
        """Get registered permission set"""
        return self.permission_sets.get(name)

    def get_all_permissions(self) -> List[Permission]:
        """Get all registered permissions"""
        all_perms = []
        for perm_set in self.permission_sets.values():
            all_perms.extend(perm_set.get_permissions())
        return all_perms
