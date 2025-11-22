"""Unit tests for permissions module"""
import pytest
from src.config.permissions import (
    PermissionAction,
    Permission,
    DynamoDBPermissionSet,
    S3PermissionSet,
    CognitoPermissionSet,
    SNSPermissionSet,
    CloudWatchPermissionSet,
    XRayPermissionSet,
    PermissionManager
)


def test_dynamodb_permission_set():
    """Test DynamoDB permission set"""
    table_arns = ["arn:aws:dynamodb:us-east-1:123456789012:table/users"]
    perm_set = DynamoDBPermissionSet(table_arns)
    perms = perm_set.get_permissions()
    
    assert len(perms) > 0
    assert all(p.effect == "Allow" for p in perms)
    assert perm_set.name == "dynamodb-permissions"


def test_s3_permission_set():
    """Test S3 permission set"""
    bucket_arns = ["arn:aws:s3:::my-bucket"]
    perm_set = S3PermissionSet(bucket_arns)
    perms = perm_set.get_permissions()
    
    assert len(perms) > 0
    assert perm_set.name == "s3-permissions"


def test_permission_manager():
    """Test permission manager"""
    manager = PermissionManager()
    
    # Register permission sets
    dynamodb_perms = DynamoDBPermissionSet(["arn:aws:dynamodb:us-east-1:123456789012:table/test"])
    manager.register_permission_set(dynamodb_perms)
    
    # Retrieve all permissions
    all_perms = manager.get_all_permissions()
    assert len(all_perms) > 0
    
    # Get specific permission set
    retrieved = manager.get_permission_set("dynamodb-permissions")
    assert retrieved is not None
