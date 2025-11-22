# Pre-Deployment Checklist

## Prerequisites
- [ ] Node.js 18+ installed (`node --version`)
- [ ] Python 3.11+ installed (`python --version`)
- [ ] AWS CLI installed (`aws --version`)
- [ ] AWS CDK installed (`cdk --version`)
- [ ] Git installed (`git --version`)

## AWS Account Setup
- [ ] AWS Account created and accessible
- [ ] AWS credentials configured (`aws sts get-caller-identity`)
- [ ] AWS region set (default: us-east-1)
- [ ] IAM user has permissions for CDK deployment
- [ ] AWS billing alerts configured

## Repository Setup
- [ ] GitHub repository created
- [ ] Repository cloned locally
- [ ] .gitignore file in place
- [ ] README.md configured with your details

## Environment Configuration
- [ ] `cdk.json` updated with your project settings
- [ ] Environment variable for `GITHUB_TOKEN` created (if using CI/CD)
- [ ] GitHub token stored in AWS Secrets Manager
- [ ] Region set in cdk.json

## Dependencies
- [ ] Run `npm install`
- [ ] Run `pip install -r requirements.txt`
- [ ] All dependencies installed without errors

## Code Quality
- [ ] Run `make check` or `pytest tests/ -v`
- [ ] Run `black src/`
- [ ] Run `flake8 src/`
- [ ] All tests passing
- [ ] No linting errors

## AWS CDK Bootstrap
- [ ] Run `cdk bootstrap` (first time only per AWS account/region)
- [ ] Bootstrap successful

## Deployment Dry-Run
- [ ] Run `cdk diff` to review changes
- [ ] Review CloudFormation template
- [ ] Verify resource names and configurations

## Initial Deployment
- [ ] Run `npm run deploy:dev` for development
- [ ] All stacks deployed successfully
- [ ] Stack outputs visible in AWS CloudFormation

## Post-Deployment Verification
- [ ] All stacks showing in CloudFormation console
- [ ] Lambda functions visible in Lambda console
- [ ] DynamoDB tables created with correct schema
- [ ] Cognito user pool created
- [ ] SNS topics created
- [ ] S3 bucket for layers created

## Lambda Function Testing
- [ ] Run health check function: `make test-health`
- [ ] Function returns success response
- [ ] CloudWatch logs show execution

## Database Verification
- [ ] DynamoDB tables have correct partition keys
- [ ] GSI (Global Secondary Indexes) created if specified
- [ ] TTL attributes configured for appropriate tables
- [ ] Point-in-time recovery enabled (production)

## Authentication Setup
- [ ] Cognito user pool created
- [ ] App client created
- [ ] Domain created for Cognito
- [ ] Authentication flows enabled

## Messaging Setup
- [ ] SNS topics created (notifications, user-events, alerts)
- [ ] Topics accessible from Lambda functions

## CI/CD Pipeline Setup (Optional)
- [ ] GitHub personal access token generated
- [ ] Token stored in AWS Secrets Manager as "github-token"
- [ ] CodePipeline created (if deploying CICDPipelineStack)
- [ ] GitHub webhook configured
- [ ] CodeBuild project created

## Monitoring Setup
- [ ] CloudWatch log groups created
- [ ] Log retention policies set
- [ ] CloudWatch alarms configured (if needed)
- [ ] X-Ray enabled (production only)

## Security Review
- [ ] IAM roles follow least-privilege principle
- [ ] No hardcoded secrets in code
- [ ] Secrets stored in Secrets Manager
- [ ] S3 buckets have appropriate access policies
- [ ] DynamoDB encrypted at rest

## Logging and Debugging
- [ ] Structured logging working in Lambda functions
- [ ] CloudWatch logs visible for all functions
- [ ] Log format is valid JSON (if using StructuredLogger)

## Performance Optimization
- [ ] Lambda memory allocated appropriately per environment
- [ ] DynamoDB provisioned with correct capacity
- [ ] Layer size optimized (no unnecessary dependencies)

## Documentation
- [ ] README.md updated with project details
- [ ] DEPLOYMENT.md reviewed and understood
- [ ] ARCHITECTURE.md reviewed for design patterns
- [ ] EXAMPLES.md reviewed for implementation patterns

## Cost Analysis
- [ ] Estimate monthly costs for resources
- [ ] Set up cost anomaly detection (optional)
- [ ] Configure budget alerts

## First Production Deployment Checklist (if applicable)
- [ ] Backup existing data (if any)
- [ ] Deployment window scheduled
- [ ] Team notified of deployment
- [ ] Rollback plan documented
- [ ] Post-deployment testing plan ready

## Post-Deployment Monitoring
- [ ] Monitor Lambda function execution metrics
- [ ] Monitor DynamoDB read/write capacity
- [ ] Monitor error rates in CloudWatch logs
- [ ] Monitor CloudFormation stack status
- [ ] Review CloudTrail logs for API calls

## Team Communication
- [ ] Team briefed on infrastructure
- [ ] Documentation shared with team
- [ ] Access credentials securely shared
- [ ] Support plan established

---

## Quick Start Commands

```bash
# 1. Setup
npm install && pip install -r requirements.txt

# 2. Verify
cdk ls

# 3. Review
cdk diff

# 4. Deploy
npm run deploy:dev

# 5. Verify
aws cloudformation describe-stacks --stack-name black-aura-dev-layers

# 6. Test
make test-health
```

## Common Issues and Solutions

### Issue: "No such file or directory: python3"
**Solution**: Ensure Python 3.11+ is installed and in PATH
```bash
which python3
python3 --version
```

### Issue: "Cannot find module 'aws_cdk'"
**Solution**: Install CDK dependencies
```bash
pip install -r requirements.txt
npm install
```

### Issue: "Access Denied" during deployment
**Solution**: Check AWS credentials and IAM permissions
```bash
aws sts get-caller-identity
aws iam get-user
```

### Issue: Secrets Manager error for GitHub token
**Solution**: Create the secret first
```bash
aws secretsmanager create-secret --name github-token --secret-string "your-token"
```

### Issue: Lambda layer not found
**Solution**: Ensure layer stack deployed before lambda stack
```bash
cdk deploy LayerStack --require-approval=never
```

---

**Status**: Ready for Deployment ✓

*Last Updated: 2024*
