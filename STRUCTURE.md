backend-black-aura/
│
├── 📄 README.md                    # Main documentation
├── 📄 PROJECT_SUMMARY.md           # Complete project overview
├── 📄 DEPLOYMENT.md                # Deployment guide
├── 📄 ARCHITECTURE.md              # Architecture and design patterns
├── 📄 EXAMPLES.md                  # Implementation examples
├── 📄 CHECKLIST.md                 # Pre-deployment checklist
│
├── 🔧 Configuration Files
│   ├── package.json                # NPM dependencies (CDK)
│   ├── tsconfig.json               # TypeScript config (CDK support)
│   ├── cdk.json                    # CDK configuration
│   ├── requirements.txt            # Python dependencies
│   ├── pytest.ini                  # Test configuration
│   ├── Makefile                    # Command shortcuts
│   └── .gitignore                  # Git ignore rules
│
├── 📁 app.py                       # ★ Main CDK Application Entry Point
│
├── 📂 src/                         # Infrastructure Code
│   │
│   ├── 📁 config/                  # Configuration Modules
│   │   ├── environment.py          # Environment config (dev/staging/prod)
│   │   ├── layers.py               # Lambda layer registry
│   │   ├── permissions.py          # Permission system (SOLID-based)
│   │   └── __init__.py
│   │
│   ├── 📁 constructs/              # Reusable CDK Constructs (Components)
│   │   ├── base_stack.py           # ★ Base stack with common features
│   │   ├── dynamodb.py             # DynamoDB table construct
│   │   ├── lambda_layer.py         # Lambda layer construct
│   │   ├── lambda_function.py      # Lambda function construct
│   │   ├── cognito.py              # Cognito user pool construct
│   │   ├── sns.py                  # SNS topic construct
│   │   ├── s3_layer_bucket.py      # S3 bucket for layers
│   │   └── __init__.py
│   │
│   ├── 📁 stacks/                  # AWS Stacks (Service Stacks)
│   │   ├── layer_stack.py          # Lambda layers + S3 storage
│   │   ├── database_stack.py       # DynamoDB tables
│   │   ├── auth_stack.py           # Cognito authentication
│   │   ├── messaging_stack.py      # SNS topics
│   │   ├── lambda_stack.py         # ★ Lambda functions + permissions
│   │   ├── cicd_pipeline_stack.py  # GitHub → CodeBuild → CodeDeploy
│   │   └── __init__.py
│   │
│   ├── 📁 utils/                   # Utility Modules
│   │   ├── logger.py               # Structured logging
│   │   ├── validator.py            # Data validation
│   │   └── __init__.py
│   │
│   └── __init__.py
│
├── 📂 lambda_layers/               # Shared Code for Lambda Functions
│   │
│   ├── 📁 shared_libs/python/      # Shared Utilities Layer
│   │   ├── __init__.py
│   │   ├── logger.py               # StructuredLogger class
│   │   ├── validator.py            # DataValidator class
│   │   └── response.py             # LambdaResponse builder
│   │
│   ├── 📁 database/python/         # Database Layer
│   │   ├── __init__.py
│   │   └── dynamodb_service.py     # DynamoDBService class
│   │
│   ├── 📁 auth/python/             # Auth Layer
│   │   ├── __init__.py
│   │   └── cognito_service.py      # CognitoService class
│   │
│   └── 📁 messaging/python/        # Messaging Layer
│       ├── __init__.py
│       └── sns_service.py          # SNSService class
│
├── 📂 lambda_functions/            # Lambda Function Handlers
│   │
│   ├── 📁 health_check/
│   │   └── health_check.py         # Health check endpoint
│   │
│   ├── 📁 create_user/
│   │   └── create_user.py          # Create user handler
│   │
│   └── 📁 notification_processor/
│       └── notification_processor.py # Process & send notifications
│
├── 📂 tests/                       # Unit Tests
│   ├── test_environment_config.py  # Config tests
│   ├── test_validator.py           # Validator tests
│   ├── test_permissions.py         # Permission system tests
│   └── __init__.py
│
└── 📂 cdk.out/                     # CDK Output (Auto-generated)
    ├── manifest.json
    ├── tree.json
    └── [stack-name].template.json


═══════════════════════════════════════════════════════════════

KEY FILES GUIDE

★ START HERE:
  • app.py - Main entry point, orchestrates all stacks
  • README.md - Complete documentation

★ INFRASTRUCTURE:
  • src/stacks/lambda_stack.py - Where Lambda functions are defined
  • src/config/permissions.py - Where permissions are managed
  • src/constructs/base_stack.py - Base for all stacks

★ LAMBDA LAYERS:
  • lambda_layers/shared_libs/python/logger.py - Logging
  • lambda_layers/shared_libs/python/validator.py - Validation
  • lambda_layers/database/python/dynamodb_service.py - DB access

★ LAMBDA FUNCTIONS:
  • lambda_functions/health_check/health_check.py - Simple example
  • lambda_functions/create_user/create_user.py - Advanced example
  • lambda_functions/notification_processor/notification_processor.py - Event processing

★ TESTING:
  • tests/ - All unit tests
  • pytest.ini - Test configuration
  • Makefile - Run: make test

═══════════════════════════════════════════════════════════════

DEPLOYMENT FLOW

1. Developer
   └─ git push to main branch

2. GitHub (Webhook)
   └─ Triggers CodePipeline

3. CodePipeline (CI/CD)
   ├─ Source: Pulls code from GitHub
   ├─ Build: Runs tests, linting, builds CDK
   └─ Deploy: CodeDeploy executes CloudFormation

4. AWS Resources Created
   ├─ Lambda functions deployed
   ├─ DynamoDB tables provisioned
   ├─ Cognito pools configured
   ├─ SNS topics created
   └─ IAM roles with permissions

5. Application Live
   └─ Ready to serve requests

═══════════════════════════════════════════════════════════════

ADDING NEW SERVICE PATTERN

1. Create Construct: src/constructs/your_service.py
2. Create Stack: src/stacks/your_stack.py
3. Add Permission Set: src/config/permissions.py
4. Create Layer (if needed): lambda_layers/your_layer/python/
5. Create Functions: lambda_functions/your_function/
6. Register in app.py
7. Deploy: npm run deploy:dev

═══════════════════════════════════════════════════════════════

COMMANDS REFERENCE

Installation:
  npm install                    # Install Node dependencies
  pip install -r requirements.txt  # Install Python dependencies

Development:
  make test                      # Run tests
  make lint                      # Check code quality
  make format                    # Format code with black
  make check                     # Run all checks
  make clean                     # Clean artifacts

Deployment:
  cdk synth                      # Generate CloudFormation
  cdk diff                       # Show changes
  npm run deploy:dev             # Deploy to dev
  npm run deploy:prod            # Deploy to prod
  cdk destroy --all --force      # Destroy all stacks

Monitoring:
  make test-health               # Test health function
  make logs-health               # Stream Lambda logs
  make logs-users                # Stream user function logs

═══════════════════════════════════════════════════════════════

QUICK START

# 1. Setup
git clone https://github.com/your-username/backend-black-aura.git
cd backend-black-aura
npm install && pip install -r requirements.txt

# 2. Configure AWS
aws configure
cdk bootstrap

# 3. Deploy
npm run deploy:dev

# 4. Verify
make test-health

# 5. Monitor
make logs-health

═══════════════════════════════════════════════════════════════

For detailed information, see:
  - README.md (start here!)
  - PROJECT_SUMMARY.md (overview)
  - DEPLOYMENT.md (how to deploy)
  - ARCHITECTURE.md (design patterns)
  - EXAMPLES.md (code examples)
  - CHECKLIST.md (verification)
