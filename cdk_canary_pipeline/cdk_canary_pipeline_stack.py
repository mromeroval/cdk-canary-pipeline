from aws_cdk import (
    Stack,
    RemovalPolicy,
)
from constructs import Construct
from aws_cdk.aws_lambda import Function, Runtime, Code, Alias, VersionOptions
from aws_cdk.aws_apigateway import LambdaRestApi, StageOptions
from aws_cdk.aws_cloudwatch import Alarm, ComparisonOperator
from aws_cdk.aws_codedeploy import LambdaDeploymentGroup, LambdaDeploymentConfig
from aws_cdk.aws_logs import LogGroup, RetentionDays
from datetime import datetime
import json
import os

class CdkCanaryPipelineStack(Stack):
    """
    CDK Stack that creates a Lambda canary deployment pipeline.
    
    This stack implements a blue-green deployment strategy where:
    - New Lambda versions are deployed gradually (10% traffic for 10 minutes)
    - CloudWatch alarms monitor for errors during deployment
    - If errors occur, deployment automatically rolls back
    - API Gateway provides a stable endpoint that routes traffic between versions
    """

    def __init__(self, scope: Construct, construct_id: str, config: dict, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Store configuration
        self.config = config
        
        # Environment Configuration
        environment = self.node.try_get_context("environment") or os.getenv("ENVIRONMENT", "dev")
        if environment not in ["dev", "qa", "prod"]:
            raise ValueError("Invalid environment.")
        print(f"Environment: {environment}")
        print(f"Using config: {config}")
        
        # Extract configuration values for this deployment
        self.alias_name = config["lambda"]["alias"]
        self.stage_name = config["lambda"]["stage"]
        self.deployment_config = config["deploymentConfig"]
        current_date = datetime.today().strftime('%d-%m-%Y')

        # Logging Infrastructure
        # Create dedicated CloudWatch log group for Lambda function logs
        # This ensures logs are organized and have proper retention policies
        log_group = LogGroup(
            scope=self,
            id="lambdaCanaryLogGroup",
            log_group_name=f"/aws/lambda/{config['lambda']['name']}",
            removal_policy=RemovalPolicy.DESTROY,  # Delete logs when stack is destroyed
            retention=RetentionDays.ONE_WEEK       # Keep logs for 7 days
        )

        # Lambda Function with Versioning
        # Create Lambda function with automatic versioning for canary deployments
        # Each deployment creates a new immutable version
        canary_lambda_function = Function(
            scope=self,
            id="CanaryLambdaFunction",
            function_name=config["lambda"]["name"],
            runtime=Runtime.PYTHON_3_13,
            handler="handler.lambda_handler",           # Entry point: handler.py -> lambda_handler()
            code=Code.from_asset("lambda"),             # Source code from ./lambda directory
            log_group=log_group,
            current_version_options=VersionOptions(
                description=f"Version deployed on {current_date}",
                removal_policy=RemovalPolicy.RETAIN     # Keep versions for rollback capability
            )
        )

        # Ensure the new version is retained even if stack is updated
        # This is critical for rollback scenarios
        new_version = canary_lambda_function.current_version
        new_version.apply_removal_policy(RemovalPolicy.RETAIN)

        # Lambda Alias for Traffic Management
        # Alias acts as a pointer to a specific version and enables traffic splitting
        # During canary deployment, traffic gradually shifts from old to new version
        alias = Alias(
            scope=self,
            id="LambdaFunctionAlias",
            alias_name=self.alias_name,  # e.g., "live" - stable endpoint name
            version=new_version          # Points to the version created above
        )
        
        # API Gateway Integration
        # Creates REST API that routes requests to Lambda alias
        # Provides stable public endpoint regardless of Lambda version changes
        LambdaRestApi(
            scope=self,
            id="CanaryLambdaApi",
            rest_api_name="Canary Lambda Service",
            handler=alias,                                           # Routes to Lambda alias (not direct version)
            deploy_options=StageOptions(stage_name=self.stage_name)  # API stage (dev/stage/prod)
        )

        # Monitoring and Alerting
        # CloudWatch alarm monitors Lambda errors during canary deployment
        # If errors exceed threshold, CodeDeploy automatically rolls back
        failure_alarm = Alarm(
            scope=self,
            id="LambdaFailureAlarm",
            metric=alias.metric_errors(),                     # Monitor errors on the alias
            threshold=1,                                      # Trigger if >= 1 error occurs
            evaluation_periods=1,                             # Check over 1 period
            alarm_name=f'{self.stack_name}-canary-alarm',
            alarm_description="Alarm when the Lambda function has one or more errors",
            comparison_operator=ComparisonOperator.GREATER_THAN_OR_EQUAL_TO_THRESHOLD
        )

        # Map string to CDK deployment config
        deployment_configs = {
            "ALL_AT_ONCE": LambdaDeploymentConfig.ALL_AT_ONCE,
            "CANARY_10_PERCENT_5_MINUTES": LambdaDeploymentConfig.CANARY_10_PERCENT_5_MINUTES,
            "CANARY_10_PERCENT_10_MINUTES": LambdaDeploymentConfig.CANARY_10_PERCENT_10_MINUTES,
            "LINEAR_10_PERCENT_EVERY_1_MINUTE": LambdaDeploymentConfig.LINEAR_10_PERCENT_EVERY_1_MINUTE
        }

        # Canary Deployment Configuration
        # CodeDeploy manages the gradual traffic shift between Lambda versions
        # CANARY_10_PERCENT_10_MINUTES: 10% traffic to new version for 10 minutes, then 100%
        # If alarm triggers during canary period, deployment rolls back automatically
        LambdaDeploymentGroup(
            scope=self,
            id="CanaryDeploymentGroup",
            alias=alias,                                                   # Manages traffic for this alias
            deployment_config=deployment_configs[self.deployment_config],  # Deployment strategy
            alarms=[failure_alarm]                                         # Rollback triggers
        )

