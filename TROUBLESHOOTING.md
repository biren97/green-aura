# Troubleshooting Guide

## Common Issues and Solutions

### Installation Issues

#### Issue: "command not found: npm"
**Problem**: Node.js not installed or not in PATH
**Solution**:
```bash
# Install Node.js from https://nodejs.org/
# Verify installation
node --version
npm --version

# On Mac with Homebrew
brew install node

# On Windows with Chocolatey
choco install nodejs

# On Linux (Ubuntu/Debian)
sudo apt-get install nodejs npm
```

#### Issue: "No such file or directory: python3"
**Problem**: Python 3.11+ not installed
**Solution**:
```bash
# Check Python version
python --version
python3 --version

# Install Python 3.11+
# From https://www.python.org/downloads/

# On Mac with Homebrew
brew install python@3.11

# On Linux (Ubuntu/Debian)
sudo apt-get install python3.11

# On Windows with Chocolatey
choco install python311
```

#### Issue: "ImportError: No module named 'aws_cdk'"
**Problem**: CDK dependencies not installed
**Solution**:
```bash
# Install Python dependencies
pip install -r requirements.txt

# Or install individually
pip install aws-cdk-lib constructs boto3

# Verify installation
python -c "import aws_cdk; print(aws_cdk.__version__)"
```

#### Issue: "npm ERR! code ERESOLVE"
**Problem**: NPM dependency conflict
**Solution**:
```bash
# Clear cache
npm cache clean --force

# Delete package-lock.json
rm package-lock.json

# Reinstall
npm install
```

---

### AWS Configuration Issues

#### Issue: "Unable to locate credentials"
**Problem**: AWS credentials not configured
**Solution**:
```bash
# Configure credentials
aws configure

# Enter your AWS Access Key ID, Secret Access Key, region, and output format

# Verify configuration
aws sts get-caller-identity

# You should see output with your Account ID and User ARN
```

#### Issue: "User: arn:aws:iam::... is not authorized to perform..."
**Problem**: IAM user lacks necessary permissions
**Solution**:
```bash
# Check your IAM permissions
aws iam get-user-policy --user-name your-username --policy-name policy-name

# Ask your AWS admin for these permissions:
# - cloudformation:*
# - lambda:*
# - dynamodb:*
# - cognito-idp:*
# - sns:*
# - s3:*
# - iam:*
# - logs:*
```

#### Issue: "This account is not bootstrapped"
**Problem**: AWS account not prepared for CDK
**Solution**:
```bash
# Bootstrap your AWS account (run once per account/region)
cdk bootstrap aws://ACCOUNT-ID/REGION

# Example
cdk bootstrap aws://123456789012/us-east-1

# Check your account ID
aws sts get-caller-identity --query Account
```

---

### CDK Deployment Issues

#### Issue: "Stack with id [name] already exists"
**Problem**: Stack name conflict
**Solution**:
```bash
# Use a different environment
cdk deploy -c environment=dev

# Or use a different stack name in cdk.json
# Edit cdk.json and change the stack_prefix

# Check existing stacks
aws cloudformation list-stacks
```

#### Issue: "No stacks selected"
**Problem**: CDK can't find stacks to deploy
**Solution**:
```bash
# List available stacks
cdk ls

# Verify app.py is in root directory
ls app.py

# Try synth first
cdk synth

# Then deploy specific stack
cdk deploy LayerStack
```

#### Issue: "Cannot find module 'src'"
**Problem**: Python import path issue
**Solution**:
```bash
# Ensure you're in the project root
pwd
# Should show: .../backend-black-aura

# Check file structure
ls src/
# Should show: __init__.py, config/, constructs/, stacks/, utils/

# Try from project root
python app.py

# If still failing, check Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

#### Issue: "Timeout waiting for stack to complete"
**Problem**: Deployment taking too long or stuck
**Solution**:
```bash
# Check stack events
aws cloudformation describe-stack-events \
  --stack-name black-aura-dev-layers

# Check Lambda function deployment
aws lambda get-function --function-name black-aura-dev-health-check

# If stuck, cancel and retry
aws cloudformation cancel-update-stack \
  --stack-name black-aura-dev-layers

# Then retry
cdk deploy LayerStack --require-approval=never
```

---

### Lambda Layer Issues

#### Issue: "Layer not found"
**Problem**: Layer wasn't deployed yet
**Solution**:
```bash
# Deploy layer stack first
cdk deploy LayerStack --require-approval=never

# Verify layer exists
aws lambda list-layers --query 'Layers[*].LayerArn'

# Check specific layer
aws lambda get-layer-version \
  --layer-name shared-libs \
  --version-number 1
```

#### Issue: "Unable to import module: logger"
**Problem**: Layer not attached to Lambda function
**Solution**:
```python
# In LambdaStack, ensure layers are attached:
lambda_function = LambdaFunction(
    self,
    "MyFunction",
    # ... other params ...
    layers=list(self.layers.values()),  # ← This line is crucial
)
```

#### Issue: "Layer is too large"
**Problem**: Layer exceeds size limit (50 MB uncompressed, 250 MB compressed)
**Solution**:
```bash
# Check layer size
du -sh lambda_layers/shared_libs/

# Remove unnecessary files
# Don't include: __pycache__, *.pyc, .pytest_cache, tests/, docs/

# Optimize dependencies
pip install --no-deps boto3  # Avoid duplicate dependencies
```

---

### Permission Issues

#### Issue: "User: arn:aws:iam::... is not authorized to perform: dynamodb:..."
**Problem**: Lambda missing DynamoDB permissions
**Solution**:
```python
# In src/stacks/lambda_stack.py, verify permissions are registered:
from src.config.permissions import DynamoDBPermissionSet

# Ensure table ARNs are correct
dynamodb_perms = DynamoDBPermissionSet([
    users_table_arn,
    notifications_table_arn,
    audit_logs_table_arn
])
self.permission_manager.register_permission_set(dynamodb_perms)
```

#### Issue: "Cognito access denied"
**Problem**: Lambda missing Cognito permissions
**Solution**:
```python
# Register Cognito permissions
from src.config.permissions import CognitoPermissionSet

cognito_perms = CognitoPermissionSet(user_pool_arn)
self.permission_manager.register_permission_set(cognito_perms)
```

---

### Lambda Execution Issues

#### Issue: "Error loading Lambda function code"
**Problem**: Function code has syntax errors
**Solution**:
```bash
# Check Lambda function syntax
python -m py_compile lambda_functions/my_function/my_function.py

# View Lambda error logs
aws logs tail /aws/lambda/black-aura-dev-my-function --follow

# Test locally with SAM
sam local invoke MyFunction -e event.json
```

#### Issue: "Handler not found"
**Problem**: Incorrect handler path
**Solution**:
```python
# Correct format: file.function_name
LambdaFunction(
    self,
    "MyFunction",
    handler="my_function.lambda_handler",  # Correct
    # handler="lambda_functions/my_function.py",  # Wrong
    code_path="lambda_functions/my_function",
)
```

#### Issue: "Cannot import layer module"
**Problem**: Layer module structure incorrect
**Solution**:
```bash
# Correct structure:
lambda_layers/
└── shared_libs/
    └── python/           # ← This "python" directory is required
        ├── __init__.py
        ├── logger.py
        └── validator.py

# In Lambda, import as:
from logger import StructuredLogger  # ← No "python" prefix
```

---

### DynamoDB Issues

#### Issue: "One or more parameter values were invalid: KeySchema"
**Problem**: Partition key configuration incorrect
**Solution**:
```python
# Correct usage:
users_table = DynamoDBTable(
    self,
    "UsersTable",
    table_name="users",
    partition_key="user_id",           # ← Required
    sort_key="email",                  # ← Optional
)
```

#### Issue: "Item exceeds maximum length"
**Problem**: Item size exceeds 400 KB DynamoDB limit
**Solution**:
```python
# Compress large data
import json
import gzip
import base64

compressed = base64.b64encode(
    gzip.compress(json.dumps(large_data).encode())
).decode()

# Store and retrieve
dynamodb_service.put_item({"data": compressed})
```

#### Issue: "Provisioned throughput exceeded"
**Problem**: DynamoDB capacity exceeded
**Solution**:
```json
{
  "context": {
    "billing_mode": "PAY_PER_REQUEST"
  }
}
```

---

### S3 Issues

#### Issue: "Access Denied" for layer bucket
**Problem**: Missing S3 permissions
**Solution**:
```python
# In LambdaStack._setup_permissions():
s3_perms = S3PermissionSet([layers_bucket_arn])
self.permission_manager.register_permission_set(s3_perms)
```

#### Issue: "NoSuchBucket"
**Problem**: Bucket doesn't exist
**Solution**:
```bash
# Check bucket exists
aws s3 ls s3://black-aura-dev-layers-bucket

# Redeploy layer stack
cdk deploy LayerStack --require-approval=never
```

---

### Cognito Issues

#### Issue: "User pool client not found"
**Problem**: App client not created
**Solution**:
```python
# In AuthStack, add client:
self.app_client = self.user_pool.add_user_pool_client(
    client_name=self.get_stack_name("app-client"),
    generate_secret=False
)
```

#### Issue: "Invalid client credentials"
**Problem**: Wrong client ID
**Solution**:
```bash
# Get correct client ID
aws cognito-idp list-user-pool-clients \
  --user-pool-id us-east-1_xxxxxxxxx

# Set in Lambda environment
COGNITO_CLIENT_ID=$(aws cognito-idp list-user-pool-clients \
  --user-pool-id $USER_POOL_ID \
  --query 'UserPoolClients[0].ClientId' \
  --output text)
```

---

### Testing Issues

#### Issue: "ModuleNotFoundError: No module named 'src'"
**Problem**: Python path not configured for tests
**Solution**:
```bash
# Run from project root
cd /path/to/backend-black-aura

# Set Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Run tests
pytest tests/ -v
```

#### Issue: "Test import errors"
**Problem**: Missing test dependencies
**Solution**:
```bash
# Install test dependencies
pip install pytest pytest-cov

# Verify installation
pytest --version

# Run with verbose output
pytest tests/ -v --tb=short
```

---

### Deployment Script Issues

#### Issue: "Permission denied" when running scripts
**Problem**: Script not executable
**Solution**:
```bash
# Make Makefile executable
chmod +x Makefile

# Run make command
make deploy-dev

# Or run directly
python app.py
cdk deploy --all
```

---

### GitHub Integration Issues

#### Issue: "Failed to find secret github-token"
**Problem**: GitHub token not stored in Secrets Manager
**Solution**:
```bash
# Create the secret
aws secretsmanager create-secret \
  --name github-token \
  --secret-string "ghp_your_token_here"

# Verify
aws secretsmanager get-secret-value --secret-id github-token
```

#### Issue: "CodePipeline fails on GitHub step"
**Problem**: GitHub token expired or invalid
**Solution**:
```bash
# Generate new GitHub token
# Go to: Settings > Developer settings > Personal access tokens
# Scopes: repo, admin:repo_hook

# Update secret
aws secretsmanager update-secret \
  --secret-id github-token \
  --secret-string "ghp_new_token_here"
```

---

### Cloud Formation Issues

#### Issue: "No output named 'LambdaArn' found"
**Problem**: Stack output not exported
**Solution**:
```python
# In BaseStack or your stack:
self.export_value("LambdaArn", function_arn)
# Or manually:
CfnOutput(
    self,
    "LambdaArn",
    value=function_arn,
    export_name=f"{self.stack_name}-lambda-arn"
)
```

#### Issue: "Stack cannot be updated because..."
**Problem**: Resource update not allowed
**Solution**:
```bash
# Destroy and recreate
cdk destroy --all --force
cdk deploy --all --require-approval=never

# Or check specific error
aws cloudformation describe-stack-events \
  --stack-name black-aura-dev-lambda
```

---

## Debugging Techniques

### Enable Verbose Output
```bash
# CDK verbose mode
cdk deploy --all --verbose

# AWS CLI verbose
export AWS_DEBUG=true
aws s3 ls

# Python debug
python -m pdb app.py
```

### Check Logs
```bash
# Lambda logs
aws logs tail /aws/lambda/black-aura-dev-health-check --follow

# CloudFormation events
aws cloudformation describe-stack-events \
  --stack-name black-aura-dev-lambda \
  --query 'StackEvents[0:10]'

# CDK synthesis debug
cdk synth > template.yaml
cat template.yaml | less
```

### Local Testing
```bash
# Test Lambda locally
sam local start-api

# Invoke function
sam local invoke HealthCheckFunction -e event.json

# Test Python imports
python -c "from src.config.environment import EnvironmentConfig; print('OK')"
```

---

## Performance Optimization

### Lambda Optimization
```python
# Adjust memory (affects CPU and cost)
# Dev: 256 MB
# Prod: 512 MB

# Reduce timeout during testing
timeout=Duration.seconds(15)  # Dev
timeout=Duration.seconds(60)  # Prod
```

### DynamoDB Optimization
```python
# Use on-demand for variable workloads
billing_mode=BillingMode.PAY_PER_REQUEST

# Use provisioned for predictable workloads
billing_mode=BillingMode.PROVISIONED
```

---

## Getting Help

### If You're Stuck

1. **Check the documentation**
   - README.md - General info
   - ARCHITECTURE.md - Design questions
   - EXAMPLES.md - Code examples
   - DEPLOYMENT.md - Deployment help

2. **Check the logs**
   - CloudWatch logs for Lambda
   - CloudFormation events
   - CDK verbose output

3. **Search for similar issues**
   - AWS Forums
   - Stack Overflow
   - GitHub Issues

4. **Create detailed issue**
   - Include error message
   - Include command you ran
   - Include relevant code
   - Include environment (OS, Python version, etc.)

---

**Remember: Most issues are one of these:**
1. Permissions missing
2. Wrong path/name
3. Dependency not installed
4. Configuration incorrect
5. Resource doesn't exist yet

**Check in this order:**
1. Read the error message carefully
2. Check relevant logs
3. Verify configuration
4. Test locally if possible
5. Check permissions
