# Black Aura - AWS Scalable Backend Infrastructure

A production-ready AWS CDK infrastructure in Python for building scalable serverless applications with Lambda, DynamoDB, Cognito, SNS, and automated CI/CD pipeline.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         GitHub Repository                       │
│                    (Webhook Triggered)                           │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      CI/CD Pipeline                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                       │
│  │  Source  │  │  Build   │  │ Deploy   │                       │
│  │ (GitHub) │→ │(CodeBuild)→ │(CodeDeploy)│                     │
│  └──────────┘  └──────────┘  └──────────┘                       │
└──────────────────────────┬─────────────────────────────────────┘
                          │
          ┌───────────────┼───────────────┐
          │               │               │
          ▼               ▼               ▼
    ┌──────────┐    ┌──────────┐   ┌──────────┐
    │  Lambda  │    │DynamoDB  │   │ Cognito  │
    │ Functions│    │  Tables  │   │UserPool  │
    └──────────┘    └──────────┘   └──────────┘
          │
    ┌─────┴─────┐
    │           │
    ▼           ▼
┌────────┐  ┌────────┐
│  SNS   │  │  S3    │
│Topics  │  │ Layers │
└────────┘  └────────┘
```

## Project Structure

```
backend-black-aura/
├── app.py                          # Main CDK application entry point
├── cdk.json                        # CDK configuration
├── package.json                    # Node dependencies
├── requirements.txt                # Python dependencies
├── tsconfig.json                   # TypeScript configuration
├── .gitignore                      # Git ignore file
│
├── src/                            # Infrastructure as Code
│   ├── config/                     # Configuration modules
│   │   ├── environment.py          # Environment configuration
│   │   ├── layers.py               # Layer definitions
│   │   └── permissions.py          # Permission management
│   │
│   ├── constructs/                 # Reusable CDK constructs
│   │   ├── base_stack.py           # Base stack with common functionality
│   │   ├── dynamodb.py             # DynamoDB table construct
│   │   ├── lambda_layer.py         # Lambda layer construct
│   │   ├── lambda_function.py      # Lambda function construct
│   │   ├── cognito.py              # Cognito construct
│   │   ├── sns.py                  # SNS topic construct
│   │   └── s3_layer_bucket.py      # S3 bucket construct
│   │
│   ├── stacks/                     # AWS stacks
│   │   ├── layer_stack.py          # Lambda layers stack
│   │   ├── database_stack.py       # DynamoDB tables stack
│   │   ├── auth_stack.py           # Cognito authentication stack
│   │   ├── messaging_stack.py      # SNS topics stack
│   │   ├── lambda_stack.py         # Lambda functions stack
│   │   └── cicd_pipeline_stack.py  # CI/CD pipeline stack
│   │
│   └── utils/                      # Utilities
│       ├── logger.py               # Structured logging
│       └── validator.py            # Data validation
│
├── lambda_layers/                  # Lambda layer code (shared)
│   ├── shared_libs/python/         # Shared utilities layer
│   │   ├── logger.py               # Logging utilities
│   │   ├── validator.py            # Validation utilities
│   │   └── response.py             # Response builder
│   ├── database/python/            # Database utilities layer
│   │   └── dynamodb_service.py     # DynamoDB wrapper
│   ├── auth/python/                # Auth utilities layer
│   │   └── cognito_service.py      # Cognito wrapper
│   └── messaging/python/           # Messaging utilities layer
│       └── sns_service.py          # SNS wrapper
│
├── lambda_functions/               # Lambda function handlers
│   ├── health_check/
│   │   └── health_check.py
│   ├── create_user/
│   │   └── create_user.py
│   └── notification_processor/
│       └── notification_processor.py
│
└── tests/                          # Unit tests
    ├── test_environment_config.py
    ├── test_validator.py
    └── test_permissions.py
```

## Features

### 1. **SOLID Architecture**
   - **Single Responsibility**: Each construct has one responsibility
   - **Open/Closed**: Extensible for new services without modifying existing code
   - **Liskov Substitution**: PermissionSet abstract base for all permission types
   - **Interface Segregation**: Focused interfaces for each service
   - **Dependency Inversion**: Depends on abstractions, not concrete implementations

### 2. **Lambda Layers for Code Sharing**
   - **Shared Libraries**: Common utilities (logging, validation, response handling)
   - **Database Layer**: DynamoDB utilities
   - **Auth Layer**: Cognito utilities
   - **Messaging Layer**: SNS utilities
   - Auto-versioned and stored in S3

### 3. **Permission Management**
   - Configuration-driven permissions
   - Permission sets for each AWS service
   - Easy to add/remove permissions without touching IAM console
   - Environment-based permission levels

### 4. **Multi-Environment Support**
   - Dev, Staging, and Production configurations
   - Environment-specific resource settings
   - Automatic tag management

### 5. **CI/CD Pipeline**
   - GitHub webhook integration
   - CodeBuild for testing and building
   - CodeDeploy for automated deployments
   - Integrated with CodePipeline

### 6. **Scalability**
   - Modular stack design
   - Easy to add new services
   - Permission system scales with new functions
   - Layer management for shared code

## Prerequisites

### Local Setup

1. **Node.js and npm**
   ```bash
   # Install Node.js 18+ from https://nodejs.org/
   node --version
   npm --version
   ```

2. **Python 3.11+**
   ```bash
   python --version
   ```

3. **AWS CLI and CDK**
   ```bash
   pip install aws-cdk-lib constructs
   npm install -g aws-cdk
   ```

4. **AWS Credentials**
   ```bash
   aws configure
   # Enter: AWS Access Key ID, AWS Secret Access Key, Default region, Default output format
   ```

### GitHub Setup (for CI/CD)

1. **Create GitHub Token**
   - Go to GitHub Settings > Developer settings > Personal access tokens
   - Generate token with `repo` and `admin:repo_hook` permissions

2. **Store in AWS Secrets Manager**
   ```bash
   aws secretsmanager create-secret \
     --name github-token \
     --secret-string "your-github-token"
   ```

## Installation & Deployment

### 1. Clone and Setup

```bash
git clone https://github.com/your-username/backend-black-aura.git
cd backend-black-aura

# Install dependencies
npm install
pip install -r requirements.txt
```

### 2. Bootstrap AWS Account

```bash
# First time only - prepares AWS account for CDK deployments
cdk bootstrap aws://ACCOUNT-ID/REGION
```

### 3. Configure for Your Environment

Edit `cdk.json`:
```json
{
  "app": "python3 app.py",
  "context": {
    "environment": "dev",
    "github_repo": "your-username/backend-black-aura",
    "github_branch": "main"
  }
}
```

### 4. Deploy Application

```bash
# Development environment
npm run deploy:dev

# Production environment
npm run deploy:prod

# View what will be deployed
cdk diff

# Deploy all stacks
cdk deploy --all --require-approval=never
```

### 5. Verify Deployment

```bash
# View stack outputs
aws cloudformation describe-stacks --stack-name black-aura-dev-layers \
  --query 'Stacks[0].Outputs'

# Test Lambda function
aws lambda invoke \
  --function-name black-aura-dev-health-check \
  --payload '{}' \
  response.json

cat response.json
```

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test
pytest tests/test_validator.py -v

# Code formatting
black src/

# Linting
flake8 src/
```

## Adding New Services

### Example: Add Email Service

1. **Create Layer Structure**
```
lambda_layers/
└── email/python/
    └── email_service.py
```

2. **Add to Layer Registry** (`src/config/layers.py`):
```python
EMAIL = LayerConfig(
    name="email",
    description="Email service utilities",
    directories=["email"],
    version="1.0.0"
)
```

3. **Create Permission Set** (`src/config/permissions.py`):
```python
class SESPermissionSet(PermissionSet):
    """SES permission set"""
    
    @property
    def name(self) -> str:
        return "ses-permissions"
    
    def get_permissions(self) -> List[Permission]:
        return [
            Permission(
                action="ses:SendEmail",
                resource="*"
            ),
            Permission(
                action="ses:SendRawEmail",
                resource="*"
            ),
        ]
```

4. **Add to Lambda Stack** (`src/stacks/lambda_stack.py`):
```python
# Register permission
ses_perms = SESPermissionSet()
self.permission_manager.register_permission_set(ses_perms)
```

5. **Create Lambda Function**:
```
lambda_functions/
└── send_email/
    └── send_email.py
```

6. **Deploy**:
```bash
cdk deploy --all --require-approval=never
```

## Environment Variables

Set in Lambda function environment:

| Variable | Purpose |
|----------|---------|
| `ENVIRONMENT` | Current environment (dev/staging/prod) |
| `LOG_LEVEL` | Logging level (INFO/DEBUG/ERROR) |
| `USERS_TABLE` | DynamoDB users table name |
| `NOTIFICATIONS_TABLE` | DynamoDB notifications table |
| `APP_CLIENT_ID` | Cognito app client ID |
| `USER_POOL_ID` | Cognito user pool ID |

## API Examples

### Health Check
```bash
curl -X GET https://your-api.lambda-url.aws/health

# Response
{
  "success": true,
  "data": {
    "status": "healthy",
    "environment": "dev",
    "timestamp": "2024-01-15T10:30:00"
  }
}
```

### Create User
```bash
curl -X POST https://your-api.lambda-url.aws/users \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "john_doe",
    "password": "SecurePass123"
  }'

# Response
{
  "success": true,
  "data": {
    "user_id": "request-id",
    "message": "User created successfully"
  }
}
```

### Send Notification
```bash
curl -X POST https://your-api.lambda-url.aws/notifications \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user-123",
    "title": "Welcome",
    "message": "Welcome to Black Aura",
    "topic_arn": "arn:aws:sns:us-east-1:123456789012:notifications"
  }'
```

## Monitoring and Logging

### CloudWatch Logs
```bash
# View Lambda logs
aws logs tail /aws/lambda/black-aura-dev-health-check --follow

# Filter for errors
aws logs filter-log-events \
  --log-group-name /aws/lambda/black-aura-dev-health-check \
  --filter-pattern "ERROR"
```

### X-Ray Tracing
```bash
# View X-Ray traces (production only)
aws xray get-trace-summaries \
  --start-time 2024-01-15T00:00:00Z \
  --end-time 2024-01-16T00:00:00Z
```

## Cleanup

```bash
# Destroy all stacks
cdk destroy --all --force

# Or destroy specific stack
aws cloudformation delete-stack --stack-name black-aura-dev-lambda
```

## Troubleshooting

### CDK Synthesis Error
```bash
# Clean cache and rebuild
rm -rf cdk.out
cdk synth
```

### Permission Denied Errors
```bash
# Ensure AWS credentials are configured
aws sts get-caller-identity

# Check IAM permissions
aws iam get-user
```

### Layer Not Found
```bash
# Verify layer exists in Lambda console
aws lambda list-layers --query 'Layers[*].LayerArn'

# Check layer compatibility
aws lambda get-layer-version --layer-name shared-libs --version-number 1
```

### Lambda Execution Errors
```bash
# View Lambda function logs
aws logs tail /aws/lambda/function-name --follow

# Invoke Lambda with detailed output
aws lambda invoke \
  --function-name function-name \
  --log-type Tail \
  response.json | jq '.LogResult' | base64 -d
```

## Security Best Practices

1. **Secrets Management**
   - Store secrets in AWS Secrets Manager
   - Never commit credentials to Git

2. **IAM Roles**
   - Use least-privilege principle
   - Regularly audit permissions

3. **Encryption**
   - Enable encryption at rest for DynamoDB
   - Use HTTPS for all communications

4. **Logging**
   - Enable CloudTrail for audit logging
   - Monitor CloudWatch logs for suspicious activity

## Performance Optimization

1. **Lambda Optimization**
   - Adjust memory allocation based on workload
   - Use layers to reduce deployment package size

2. **DynamoDB Optimization**
   - Use on-demand billing for variable workloads
   - Configure appropriate TTL for data cleanup

3. **Caching**
   - Implement CloudFront for static content
   - Use Lambda response caching

## Contributing

1. Create feature branch: `git checkout -b feature/new-service`
2. Make changes and test: `pytest tests/ -v`
3. Format code: `black src/`
4. Lint code: `flake8 src/`
5. Commit: `git commit -am 'Add new service'`
6. Push: `git push origin feature/new-service`
7. Create Pull Request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- GitHub Issues: https://github.com/your-username/backend-black-aura/issues
- Email: your-email@example.com

## Roadmap

- [ ] API Gateway integration
- [ ] WebSocket support
- [ ] GraphQL schema
- [ ] Enhanced monitoring dashboard
- [ ] Auto-scaling policies
- [ ] Database migration tools
- [ ] Event streaming with Kinesis
- [ ] Machine Learning inference layer

---

**Built with AWS CDK | Serverless | Production-Ready**
