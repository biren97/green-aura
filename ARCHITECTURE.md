# Architecture Documentation

## Design Principles

This application follows **SOLID principles** for maintainable, scalable infrastructure:

### Single Responsibility Principle (SRP)
Each class/module has one reason to change:
- `DynamoDBTable`: Manages only DynamoDB tables
- `CognitoUserPool`: Manages only Cognito pools
- `LambdaLayer`: Manages only Lambda layers
- `PermissionManager`: Manages only permissions

### Open/Closed Principle (OCP)
Open for extension, closed for modification:
- Add new permission sets without modifying existing ones
- New Lambda functions added without changing base constructs
- New stacks added to pipeline automatically

### Liskov Substitution Principle (LSP)
Subtypes must be substitutable:
- All `PermissionSet` subclasses can be used interchangeably
- `BaseStack` subclasses follow same interface pattern

### Interface Segregation Principle (ISP)
Don't depend on interfaces you don't use:
- `PermissionManager` only exposes permission-related methods
- Lambda layer abstracts only necessary properties

### Dependency Inversion Principle (DIP)
Depend on abstractions, not concretions:
- `LambdaStack` depends on `PermissionSet` abstract class
- Services use abstracted AWS SDK interfaces

## Layer System

### Shared Utilities Layer
Location: `lambda_layers/shared_libs/python/`

Contains:
- **logger.py**: Structured JSON logging for all functions
- **validator.py**: Data validation utilities
- **response.py**: Lambda response builder with status codes

Usage in Lambda:
```python
from logger import StructuredLogger
from response import LambdaResponse

logger = StructuredLogger(__name__)

def lambda_handler(event, context):
    logger.info("Processing event")
    return LambdaResponse.success({"data": "..."})
```

### Service-Specific Layers

#### Database Layer
- `dynamodb_service.py`: High-level DynamoDB operations
- Methods: `put_item()`, `get_item()`, `query()`, `scan()`, `update_item()`, `delete_item()`

#### Auth Layer
- `cognito_service.py`: Cognito authentication operations
- Methods: `authenticate()`, `get_user()`, `update_user_attributes()`

#### Messaging Layer
- `sns_service.py`: SNS messaging operations
- Methods: `publish_message()`, `publish_to_phone()`

## Permission System

### Architecture
```
┌─────────────────────────────────┐
│  PermissionManager              │
│  (Central registry)             │
└────────────────┬────────────────┘
                 │
      ┌──────────┼──────────┬────────────┬──────────┐
      │          │          │            │          │
      ▼          ▼          ▼            ▼          ▼
  DynamoDB    S3       Cognito        SNS      CloudWatch
  PermSet    PermSet   PermSet        PermSet   PermSet
```

### Adding New Permission Set

1. Extend `PermissionSet` abstract class:
```python
class NewServicePermissionSet(PermissionSet):
    @property
    def name(self) -> str:
        return "new-service-permissions"
    
    def get_permissions(self) -> List[Permission]:
        return [
            Permission(
                action="service:Action",
                resource="arn:aws:service:region:account:resource"
            )
        ]
```

2. Register in `LambdaStack`:
```python
new_service_perms = NewServicePermissionSet()
self.permission_manager.register_permission_set(new_service_perms)
```

3. Apply to Lambda roles:
```python
for perm in self.permission_manager.get_all_permissions():
    self._apply_permission(function.role, perm)
```

## Stack Dependency Graph

```
┌─────────────────┐
│  LayerStack     │ (Base - no dependencies)
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌────────────────┐  ┌────────────────┐
│ DatabaseStack  │  │   AuthStack    │
└────────┬───────┘  └────────┬───────┘
         │                   │
         ▼                   ▼
┌────────────────┐  ┌────────────────┐
│ MessagingStack │  │   LambdaStack  │
└────────┬───────┘  └────────┬───────┘
         │                   │
         └───────────┬───────┘
                     │
                     ▼
            ┌─────────────────┐
            │ CICDPipelineSt. │
            └─────────────────┘
```

## Configuration System

### Environment Configuration
```python
EnvironmentConfig:
  - name: "black-aura"
  - stage: Environment.DEV | STAGING | PROD
  - lambda_memory: 256 (dev) → 512 (prod)
  - lambda_timeout: 60
  - enable_xray: False (dev) → True (prod)
  - log_retention_days: 7 (dev) → 30 (prod)
```

### Layer Registry
Centralized configuration for all Lambda layers:
```python
LayerRegistry:
  - SHARED_LIBS
  - DATABASE
  - AUTH
  - MESSAGING
```

## Adding New Services

### Example: Adding ElastiCache

1. **Create Construct** (`src/constructs/elasticache.py`):
```python
class ElastiCacheCluster(Construct):
    def __init__(self, scope, construct_id, cluster_name, ...):
        self.cluster = ElastiCache.create_cache_cluster(...)
```

2. **Create Stack** (`src/stacks/cache_stack.py`):
```python
class CacheStack(BaseStack):
    def __init__(self, scope, config, ...):
        self.cache = ElastiCacheCluster(...)
```

3. **Add Permission Set**:
```python
class ElastiCachePermissionSet(PermissionSet):
    def get_permissions(self) -> List[Permission]:
        return [Permission("elasticache:DescribeCacheClusters", "*")]
```

4. **Integrate in Main App** (`app.py`):
```python
cache_stack = CacheStack(app, config, env=aws_env)
lambda_stack.add_dependency(cache_stack)
```

5. **Extend Lambda Functions**:
```python
redis_service = RedisService(cache_endpoint)
data = redis_service.get(key)
```

## Testing Strategy

### Unit Tests
- Configuration validation
- Permission generation
- Validation utilities
- Response building

### Integration Tests (Future)
- Lambda to DynamoDB
- Lambda to Cognito
- Lambda to SNS

### Load Tests (Future)
- Lambda concurrent execution
- DynamoDB throughput
- API response times

## Deployment Pipeline

### Source Stage
- GitHub webhook triggers on push
- Pulls code to CodeBuild

### Build Stage
- Install dependencies: `pip install -r requirements.txt`
- Run tests: `pytest tests/`
- Code quality: `flake8`, `black`
- Synthesize CDK: `cdk synth`

### Deploy Stage
- CloudFormation creates/updates stacks
- Lambda layers uploaded to S3
- DynamoDB tables created
- Cognito pools configured
- SNS topics created

## Monitoring Architecture

### CloudWatch Logs
- `/aws/lambda/*` - Lambda execution logs
- `/aws/dynamodb/*` - DynamoDB operations
- All logs use structured JSON format

### CloudWatch Metrics (Production)
- Lambda invocations, duration, errors
- DynamoDB read/write capacity
- API Gateway requests
- Error rates and latency

### X-Ray Tracing (Production)
- Lambda execution traces
- Service map visualization
- Performance analysis
- Error debugging

## Security Architecture

### IAM Strategy
- Least privilege permissions
- Service-specific roles
- Temporary credentials only
- No hardcoded secrets

### Data Protection
- DynamoDB encryption at rest
- S3 versioning and MFA delete
- HTTPS only for all communications
- Secrets Manager for sensitive data

### Network Security
- VPC deployment (future)
- Security groups per service
- No public Lambda execution
- Private DynamoDB endpoints

## Cost Optimization

### DynamoDB
- On-demand billing for variable workloads
- TTL for automatic cleanup
- Point-in-time recovery in production only

### Lambda
- Appropriate memory allocation per environment
- Layer caching reduces deployment package size
- Efficient code to minimize execution time

### Storage
- S3 lifecycle policies for old versions
- CloudFront for layer distribution (future)

## Scalability Considerations

### Horizontal Scaling
- DynamoDB Global Tables (multi-region)
- Lambda auto-scaling via Reserved Concurrency
- CloudFront distribution for API (future)

### Vertical Scaling
- Increased Lambda memory → CPU
- DynamoDB provisioned capacity
- S3 Transfer Acceleration (future)

### Code Reusability
- Layers reduce duplication
- Constructs enable pattern reuse
- Permission sets simplify access control

---

For implementation examples, see the `EXAMPLES.md` file.
