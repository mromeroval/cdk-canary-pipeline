
# CDK Canary Pipeline

A production-ready AWS CDK application that implements Lambda canary deployments with automatic rollback capabilities.

## 🏗️ Architecture

This project creates:

- **Lambda Function** with versioning and aliases
- **API Gateway** for HTTP endpoints
- **CloudWatch Alarms** for monitoring
- **CodeDeploy** for blue-green canary deployments
- **Environment-specific configurations**

## 📁 Project Structure

```bash
├── app.py                          # CDK app entry point
├── cdk.json                        # CDK configuration (minimal)
├── config/                         # Environment configurations
│   ├── dev.json                    # Development environment
│   ├── qa.json                     # QA environment
│   └── prod.json                   # Production environment
├── cdk_canary_pipeline/
│   └── cdk_canary_pipeline_stack.py # Main CDK stack
├── lambda/
│   └── handler.py                  # Lambda function code
└── tests/
    └── unit/                       # Unit tests
```

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Bootstrap CDK (one-time setup)
cdk bootstrap
```

### 2. Configure Environment

Update your AWS credentials and ensure you have the right permissions for CDK deployments.

### 3. Deploy

```bash
# Deploy to development
cdk deploy --context environment=dev

# Deploy to QA  
cdk deploy --context environment=qa

# Deploy to production
cdk deploy --context environment=prod
```

## 🔧 Configuration Management

### Environment-Specific Configs

Each environment has its own configuration file in the `config/` directory:

#### config/dev.json

```json
{
  "region": "us-east-1",
  "lambda": {
    "name": "canary-function-dev",
    "alias": "live",
    "stage": "dev"
  },
  "deploymentConfig": "CANARY_10_PERCENT_5_MINUTES",
  "tags": {
    "Environment": "DEV",
    "IaC": "CDK"
  }
}
```

### Key Benefits of This Approach

✅ **Separation of Concerns**: Configuration separate from code  
✅ **Environment Isolation**: Each environment has its own settings  
✅ **Easy Maintenance**: Update configs without touching code  
✅ **Version Control**: Track configuration changes  
✅ **Validation**: Built-in config validation  

## 📋 Available Commands

```bash
# CDK commands
cdk synth --context environment=dev    # Generate CloudFormation template
cdk diff --context environment=dev     # Show deployment differences
cdk deploy --context environment=dev   # Deploy to environment
cdk destroy --context environment=dev  # Destroy environment

# Testing commands
pytest tests/                          # Run all unit tests
pytest tests/unit/                     # Run unit tests only
pytest -v                              # Run tests with verbose output

# Coverage commands (recommended approach)
coverage erase                         # Clear previous coverage data
python3 -m coverage run --branch --source=cdk_canary_pipeline -m pytest  # Run with coverage
coverage report                        # Show coverage report
```

## 🧪 Testing Implementation

### Test Structure

The project includes comprehensive unit tests for the CDK stack:

```bash
tests/
├── __init__.py
└── unit/
    ├── __init__.py
    └── test_cdk_canary_pipeline_stack.py    # Stack unit tests
```

### Test Coverage

The unit tests currently validate:

#### 🔍 Infrastructure Components

- **Lambda Function**: Validates runtime, handler, function name, and code deployment
- **IAM Roles**: Ensures proper Lambda execution role and trust relationships

### Running Tests

#### Basic Test Execution

```bash
# Run all tests
pytest

# Run with detailed output
pytest -v

# Run specific test file
pytest tests/unit/test_cdk_canary_pipeline_stack.py
```

#### Coverage Analysis

```bash
# Erase previous coverage data
coverage erase

# Run tests with coverage tracking (includes branch coverage)
python3 -m coverage run --branch --source=cdk_canary_pipeline -m pytest

# Generate coverage report
coverage report

# Generate HTML coverage report
coverage html

# View HTML coverage report
open htmlcov/index.html
```

## 🔧 Deployment Strategies

### Canary Deployment Configuration

The project supports different canary deployment strategies:

- **CANARY_10_PERCENT_5_MINUTES**: 10% traffic for 5 minutes (dev)
- **CANARY_10_PERCENT_15_MINUTES**: 10% traffic for 15 minutes (qa)  
- **CANARY_10_PERCENT_30_MINUTES**: 10% traffic for 30 minutes (prod)

### Manual Deployment Commands

```bash
# Deploy with CDK directly
cdk deploy --context environment=dev

# Deploy with approval
cdk deploy --context environment=prod

# Show differences before deploying
cdk diff --context environment=dev

# List all stacks
cdk list --context environment=dev
```

## 🏷️ Best Practices Implemented

### ✅ Configuration Management

- **Separate config files** per environment
- **External configuration** loading
- **Validation** of required fields
- **Environment isolation**

### ✅ Deployment Safety

- **Canary deployments** with automatic rollback
- **CloudWatch alarms** for monitoring
- **Immutable versions** for rollback capability
- **Environment-specific** deployment configs

## 🚨 Important Notes

1. **Region Configuration**: Each environment can use different AWS regions
2. **Resource Naming**: Stack names include environment prefix for isolation
3. **Cost Management**: Remember to destroy dev/test environments when not needed

## 📚 Additional Resources

- [AWS CDK Developer Guide](https://docs.aws.amazon.com/cdk/v2/guide/)
- [Lambda Canary Deployments](https://docs.aws.amazon.com/codedeploy/latest/userguide/applications-create-lambda.html)
- [CDK Best Practices](https://docs.aws.amazon.com/cdk/v2/guide/best-practices.html)
