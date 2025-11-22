# Implementation Examples

## Lambda Function Examples

### Example 1: Health Check Function

```python
# lambda_functions/health_check/health_check.py
from logger import StructuredLogger
from response import LambdaResponse
import os

logger = StructuredLogger(__name__)

def lambda_handler(event, context):
    """Health check endpoint"""
    logger.info("Health check invoked")
    
    return LambdaResponse.success({
        "status": "healthy",
        "environment": os.environ.get("ENVIRONMENT"),
        "timestamp": str(__import__("datetime").datetime.utcnow())
    })
```

### Example 2: API Gateway Integration

```python
# Lambda function with API Gateway
def lambda_handler(event, context):
    """Handle API Gateway request"""
    try:
        # Parse query parameters
        query_params = event.get("queryStringParameters", {})
        
        # Parse path parameters
        path_params = event.get("pathParameters", {})
        
        # Your business logic here
        
        return LambdaResponse.success({
            "message": "Success",
            "data": {}
        })
    except Exception as e:
        logger.error("Request failed", error=e)
        return LambdaResponse.error(
            message=str(e),
            error_code="REQUEST_ERROR",
            status_code=400
        )
```

### Example 3: DynamoDB Operations

```python
# lambda_functions/query_users/query_users.py
from dynamodb_service import DynamoDBService
from logger import StructuredLogger
from response import LambdaResponse
import os

logger = StructuredLogger(__name__)

def lambda_handler(event, context):
    """Query users from DynamoDB"""
    try:
        # Initialize service
        db_service = DynamoDBService(os.environ["USERS_TABLE"])
        
        # Get user by ID
        user = db_service.get_item({"user_id": event["user_id"]})
        
        if not user:
            return LambdaResponse.error(
                "User not found",
                error_code="NOT_FOUND",
                status_code=404
            )
        
        return LambdaResponse.success(user)
    except Exception as e:
        logger.error("Query failed", error=e)
        return LambdaResponse.error(
            "Database error",
            error_code="DB_ERROR",
            status_code=500
        )
```

### Example 4: SNS Publishing

```python
# lambda_functions/send_notification/send_notification.py
from sns_service import SNSService
from logger import StructuredLogger
from response import LambdaResponse
import json

logger = StructuredLogger(__name__)

def lambda_handler(event, context):
    """Send notification via SNS"""
    try:
        body = json.loads(event["body"])
        
        sns_service = SNSService()
        message_id = sns_service.publish_message(
            topic_arn=body["topic_arn"],
            subject=body["subject"],
            message=body["message"]
        )
        
        logger.info(f"Notification sent: {message_id}")
        return LambdaResponse.success({"message_id": message_id})
    except Exception as e:
        logger.error("SNS publish failed", error=e)
        return LambdaResponse.error(
            "Publishing failed",
            error_code="PUBLISH_ERROR",
            status_code=500
        )
```

### Example 5: Cognito Authentication

```python
# lambda_functions/authenticate/authenticate.py
from cognito_service import CognitoService
from logger import StructuredLogger
from response import LambdaResponse
from validator import DataValidator
import json
import os

logger = StructuredLogger(__name__)

def lambda_handler(event, context):
    """Authenticate user with Cognito"""
    try:
        body = json.loads(event["body"])
        
        # Validate input
        if not DataValidator.validate_email(body.get("email")):
            return LambdaResponse.error(
                "Invalid email",
                error_code="INVALID_EMAIL",
                status_code=400
            )
        
        # Authenticate
        cognito = CognitoService(
            user_pool_id=os.environ["USER_POOL_ID"],
            client_id=os.environ["APP_CLIENT_ID"]
        )
        
        auth_result = cognito.authenticate(
            username=body["email"],
            password=body["password"]
        )
        
        return LambdaResponse.success({
            "access_token": auth_result.get("AccessToken"),
            "token_type": "Bearer",
            "expires_in": auth_result.get("ExpiresIn")
        })
    except Exception as e:
        logger.error("Authentication failed", error=e)
        return LambdaResponse.error(
            "Authentication failed",
            error_code="AUTH_ERROR",
            status_code=401
        )
```

## Adding New Stacks

### Example: S3 Bucket Stack

```python
# src/stacks/s3_bucket_stack.py
from aws_cdk import aws_s3 as s3, RemovalPolicy
from src.constructs.base_stack import BaseStack
from src.config.environment import EnvironmentConfig
from constructs import Construct

class S3BucketStack(BaseStack):
    """Stack for S3 buckets"""
    
    def __init__(self, scope: Construct, config: EnvironmentConfig, **kwargs):
        super().__init__(
            scope,
            "S3BucketStack",
            config,
            description="Stack for S3 storage",
            **kwargs
        )
        
        # Data bucket
        self.data_bucket = s3.Bucket(
            self,
            "DataBucket",
            bucket_name=self.get_stack_name("data"),
            removal_policy=self.remove_policy_to_destroy(),
            versioned=True
        )
        
        self.export_value("DataBucketName", self.data_bucket.bucket_name)
        self.export_value("DataBucketArn", self.data_bucket.bucket_arn)
```

## Adding New Constructs

### Example: RDS Database Construct

```python
# src/constructs/rds_database.py
from aws_cdk import aws_rds as rds, aws_ec2 as ec2
from constructs import Construct

class RDSDatabase(Construct):
    """RDS database construct"""
    
    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        database_name: str,
        engine: rds.DatabaseClusterEngine = None,
        **kwargs
    ):
        super().__init__(scope, construct_id)
        
        self.db = rds.DatabaseCluster(
            self,
            "Database",
            engine=engine or rds.DatabaseClusterEngine.aurora_mysql(
                version=rds.AuroraMysqlEngineVersion.VER_5_7_12
            ),
            database_name=database_name,
            **kwargs
        )
    
    @property
    def db_cluster_endpoint(self) -> str:
        return self.db.cluster_endpoint.hostname
```

## Permission System Examples

### Example: Adding ElastiCache Permissions

```python
# src/config/permissions.py
class ElastiCachePermissionSet(PermissionSet):
    """ElastiCache permission set"""
    
    def __init__(self, cluster_arn: str):
        self.cluster_arn = cluster_arn
    
    @property
    def name(self) -> str:
        return "elasticache-permissions"
    
    def get_permissions(self) -> List[Permission]:
        return [
            Permission(
                action="elasticache:DescribeCacheClusters",
                resource=self.cluster_arn
            ),
            Permission(
                action="elasticache:DescribeReplicationGroups",
                resource=self.cluster_arn
            ),
            Permission(
                action="elasticache:DescribeCacheNodes",
                resource=self.cluster_arn
            ),
        ]
```

Register in Lambda Stack:
```python
# In LambdaStack._setup_permissions()
elasticache_perms = ElastiCachePermissionSet(cache_cluster_arn)
self.permission_manager.register_permission_set(elasticache_perms)
```

## Testing Examples

### Unit Test: Permission Set

```python
# tests/test_elasticache_permissions.py
import pytest
from src.config.permissions import ElastiCachePermissionSet

def test_elasticache_permission_set():
    """Test ElastiCache permissions"""
    cluster_arn = "arn:aws:elasticache:us-east-1:123456789012:cluster:my-cluster"
    perm_set = ElastiCachePermissionSet(cluster_arn)
    
    perms = perm_set.get_permissions()
    assert len(perms) == 3
    assert perm_set.name == "elasticache-permissions"
    assert all(p.effect == "Allow" for p in perms)
```

### Unit Test: Lambda Handler

```python
# tests/test_health_check.py
import json
import sys
from unittest.mock import Mock

# Mock the layer modules
sys.modules['logger'] = Mock()
sys.modules['response'] = Mock()

def test_health_check_handler():
    """Test health check handler"""
    from lambda_functions.health_check.health_check import lambda_handler
    
    event = {}
    context = Mock(request_id="test-123", function_name="test-func")
    
    response = lambda_handler(event, context)
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["success"] is True
    assert body["data"]["status"] == "healthy"
```

## Deployment Examples

### Deploy Specific Stack

```bash
# Deploy only database stack
cdk deploy DatabaseStack --require-approval=never

# Deploy multiple stacks
cdk deploy LayerStack DatabaseStack --require-approval=never
```

### Deploy with Context Variables

```bash
# Set environment to production
cdk deploy --all --require-approval=never \
  -c environment=prod \
  -c github_repo=your-org/backend-black-aura

# Set AWS region
cdk deploy --all --require-approval=never \
  -c environment=prod \
  -c region=eu-west-1
```

### Synth and Review

```bash
# Generate CloudFormation template
cdk synth > template.yaml

# View synthesized template
cat template.yaml | less

# Compare changes
cdk diff > changes.txt
```

## Local Development

### Running Tests Locally

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run tests with coverage
pytest tests/ -v --cov=src --cov-report=html

# View coverage report
open htmlcov/index.html

# Run specific test
pytest tests/test_permissions.py::test_dynamodb_permission_set -v
```

### Code Quality

```bash
# Format code
black src/ lambda_layers/ tests/

# Check formatting
black --check src/

# Lint code
flake8 src/ lambda_layers/

# Run all checks
black src/ && flake8 src/ && pytest tests/ -v
```

### Local Lambda Testing

```bash
# Install SAM CLI
pip install aws-sam-cli

# Test Lambda locally
sam local start-api

# Invoke function locally
sam local invoke HealthCheckFunction -e event.json
```

---

For more examples, check the individual files in:
- `lambda_functions/` - Working Lambda handlers
- `src/constructs/` - Reusable CDK constructs
- `src/config/` - Configuration examples
- `tests/` - Test examples
