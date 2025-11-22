# Deployment Guide

## Quick Start

### Prerequisites Check
```bash
node --version  # Should be 18+
python --version  # Should be 3.11+
aws --version  # Should be latest
```

### Step 1: Clone Repository
```bash
git clone https://github.com/your-username/backend-black-aura.git
cd backend-black-aura
```

### Step 2: Install Dependencies
```bash
npm install
pip install -r requirements.txt

# Optional: Use virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Step 3: AWS Configuration
```bash
aws configure
# Enter your AWS credentials and region
```

### Step 4: Bootstrap (First Time Only)
```bash
cdk bootstrap aws://YOUR_ACCOUNT_ID/us-east-1
```

### Step 5: Deploy
```bash
# Development
npm run deploy:dev

# Production
npm run deploy:prod
```

## Environment-Specific Deployment

### Development Environment
- Lower memory allocation
- XRay disabled
- 7-day log retention
- Destroy on cleanup

```bash
cdk deploy --all --require-approval=never -c environment=dev
```

### Staging Environment
- Medium resources
- XRay enabled
- 14-day log retention
- Retain on cleanup

```bash
cdk deploy --all --require-approval=never -c environment=staging
```

### Production Environment
- Higher memory allocation
- XRay enabled
- 30-day log retention
- Point-in-time recovery enabled
- Detailed monitoring

```bash
cdk deploy --all --require-approval=never -c environment=prod
```

## CI/CD Setup

### GitHub Configuration

1. **Generate GitHub Personal Access Token**
   - Settings → Developer settings → Personal access tokens
   - Scopes: `repo`, `admin:repo_hook`

2. **Store in AWS Secrets Manager**
   ```bash
   aws secretsmanager create-secret \
     --name github-token \
     --secret-string "ghp_your_token_here"
   ```

3. **Update cdk.json**
   ```json
   {
     "context": {
       "github_repo": "your-username/backend-black-aura",
       "github_branch": "main"
     }
   }
   ```

4. **Deploy Pipeline**
   ```bash
   cdk deploy CICDPipelineStack --require-approval=never
   ```

## Verifying Deployment

```bash
# List all stacks
aws cloudformation list-stacks --query 'StackSummaries[?StackStatus!=`DELETE_COMPLETE`]'

# Get stack outputs
aws cloudformation describe-stacks \
  --stack-name black-aura-dev-layers \
  --query 'Stacks[0].Outputs'

# Test Lambda function
aws lambda invoke \
  --function-name black-aura-dev-health-check \
  --payload '{}' \
  response.json

cat response.json
```

## Rollback

```bash
# Rollback a failed deployment
aws cloudformation cancel-update-stack \
  --stack-name black-aura-dev-lambda

# Or delete and redeploy
cdk destroy --all --force
cdk deploy --all --require-approval=never
```

## Monitoring After Deployment

```bash
# Watch Lambda logs in real-time
aws logs tail /aws/lambda/black-aura-dev-health-check --follow

# Get Lambda metrics
aws cloudwatch get-metric-statistics \
  --namespace AWS/Lambda \
  --metric-name Invocations \
  --dimensions Name=FunctionName,Value=black-aura-dev-health-check \
  --start-time 2024-01-15T00:00:00Z \
  --end-time 2024-01-16T00:00:00Z \
  --period 3600 \
  --statistics Sum

# Check DynamoDB tables
aws dynamodb describe-table --table-name black-aura-dev-users
```

## Updating Layers

After modifying layer code:

```bash
# Update only the layer stack
cdk deploy LayerStack --require-approval=never

# Update all dependent stacks
cdk deploy --all --require-approval=never
```

## Adding New Lambda Functions

1. Create function directory:
   ```bash
   mkdir -p lambda_functions/my_function
   ```

2. Create handler:
   ```bash
   cat > lambda_functions/my_function/my_function.py << 'EOF'
   from logger import StructuredLogger
   from response import LambdaResponse
   
   logger = StructuredLogger(__name__)
   
   def lambda_handler(event, context):
       logger.info("Function invoked")
       return LambdaResponse.success({"message": "success"})
   EOF
   ```

3. Add to LambdaStack:
   ```python
   # In src/stacks/lambda_stack.py
   my_function = LambdaFunction(
       self,
       "MyFunction",
       function_name=self.get_stack_name("my-function"),
       handler="my_function.lambda_handler",
       code_path="lambda_functions/my_function",
       layers=list(self.layers.values())
   )
   ```

4. Deploy:
   ```bash
   cdk deploy --all --require-approval=never
   ```

## Troubleshooting Deployment

### CDK Validation Errors
```bash
# Clear cache
rm -rf cdk.out node_modules
npm install
cdk synth
```

### AWS Credentials Issues
```bash
# Verify credentials
aws sts get-caller-identity

# Use specific profile
export AWS_PROFILE=your-profile
cdk deploy --all
```

### Missing Permissions
```bash
# Check IAM policies
aws iam get-user-policy --user-name your-user --policy-name PolicyName

# Grant CDK deploy permissions to IAM user/role
```

### Stack Deletion Failures
```bash
# View stack events
aws cloudformation describe-stack-events \
  --stack-name black-aura-dev-lambda \
  --query 'StackEvents[0:5]'

# Force delete (use with caution)
aws cloudformation delete-stack --stack-name black-aura-dev-lambda --force
```

## Cost Optimization

```bash
# Switch to on-demand billing for DynamoDB
# Edit database_stack.py and change BillingMode

# Reduce Lambda memory during development
# Edit src/config/environment.py

# Set up budget alerts
aws budgets create-budget \
  --account-id YOUR_ACCOUNT_ID \
  --budget file://budget.json \
  --notifications-with-subscribers file://notifications.json
```

## Recovery and Backup

```bash
# Export DynamoDB table
aws dynamodb export-table-to-point-in-time \
  --table-arn arn:aws:dynamodb:us-east-1:123456789012:table/users \
  --s3-bucket my-backup-bucket \
  --s3-prefix exports/

# Restore DynamoDB table
aws dynamodb restore-table-from-backup \
  --target-table-name users-backup \
  --backup-arn arn:aws:dynamodb:us-east-1:123456789012:table/users/backup/1234567890
```
