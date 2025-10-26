#!/usr/bin/env python3
"""
CDK Application Entry Point

This file initializes and configures the CDK application for canary deployments.
It reads environment-specific configuration from external JSON files and creates
the appropriate stack with proper AWS account, region, and tagging.

Usage:
  cdk deploy --context environment=dev
  cdk deploy --context environment=qa  
  cdk deploy --context environment=prod
"""

import json
import os
from  aws_cdk import App, Environment
from cdk_canary_pipeline.cdk_canary_pipeline_stack import CdkCanaryPipelineStack
from cdk_canary_pipeline.pipeline_stack import PipelineStack

def load_config(config_path: str) -> dict:
    """Load configuration from JSON file"""
    with open(config_path, 'r') as config_file:
        return json.load(config_file)

# Initialize CDK Application
app = App()

# Load Environment Configuration
environment = app.node.try_get_context("environment")
if not environment:
    raise ValueError("Missing environment. Use: cdk deploy --context environment=dev")

# Get config file path from cdk.json context
config_file_key = app.node.try_get_context(environment)
if not config_file_key:
    raise ValueError(f"Environment '{environment}' not found in cdk.json context")

# Load environment-specific configuration
config_path = os.path.join(os.path.dirname(__file__), config_file_key)
if not os.path.exists(config_path):
    raise ValueError(f"Config file not found: {config_path}")

environment_config = load_config(config_path)

# Extract deployment parameters
prefix = app.node.try_get_context("prefix")
region = environment_config["region"]
tags = environment_config.get("tags", {})

# Generate stack name
stack_name = f'{prefix}-stack-{environment}'

# Create and Configure Stack
CdkCanaryPipelineStack(
    app,
    stack_name,
    env=Environment(region=region),
    config=environment_config,  # Pass the full config to the stack
    tags=tags
)

PipelineStack(
    app,
    "cdk-pipeline-stack",
    env=Environment(region=region),
    config=environment_config,  # Pass the loaded config to pipeline stack
    tags=tags
)

# Synthesize CloudFormation template
app.synth()
