from aws_cdk import App, Environment
from aws_cdk.assertions import Template, Match
from cdk_canary_pipeline.cdk_canary_pipeline_stack import CdkCanaryPipelineStack

contextMock = {
    "environment": "qa",
    "prefix": "canary-pipeline",
    "dev": "config/dev.json",
    "qa": "config/qa.json", 
    "prod": "config/prod.json",
}

environmentConfigMock = {
  "region": "us-east-1",
  "lambda": {
    "name": "canary-function-qa",
    "alias": "live",
    "stage": "qa"
  },
  "deploymentConfig": "CANARY_10_PERCENT_5_MINUTES",
  "tags": {
    "App": "cdk-canary-pipeline",
    "Environment": "QA",
    "IaC": "CDK"
  }
}


app = App(context=contextMock)
environment_config=environmentConfigMock
environment = app.node.try_get_context("environment")
region = environment_config["region"]
tags = environment_config["tags"]
prefix = app.node.try_get_context("prefix")
stack_name = f'{prefix}-stack-{environment}'

stack = CdkCanaryPipelineStack(
    app,
    stack_name,
    env = Environment(region = region),
    config=environment_config,
    tags=tags,
)

template = Template.from_stack(stack)


def test_lambda_function():
    template.has_resource_properties(
        "AWS::IAM::Role",
        {
            "AssumeRolePolicyDocument": {
              "Statement": [
                {
                  "Action": "sts:AssumeRole",
                  "Effect": "Allow",
                  "Principal": {
                    "Service": "lambda.amazonaws.com"
                  }
                }
              ],
              "Version": "2012-10-17"
            },
            "ManagedPolicyArns": [
              {
                "Fn::Join": [
                  "",
                  [
                    "arn:",
                    {
                      "Ref": "AWS::Partition"
                    },
                    ":iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
                  ]
                ]
              }
            ]
      }
    )

    template.has_resource_properties(
        "AWS::Lambda::Function",
        {
        "Code": {
          "S3Bucket": Match.any_value(),
          "S3Key": Match.any_value()
        },
        "Role": {
          "Fn::GetAtt": [
            Match.any_value(),
            "Arn"
          ]
        },
        "FunctionName": environmentConfigMock["lambda"]["name"],
        "Handler": "handler.lambda_handler",
        "Runtime": "python3.13"
      }
    )