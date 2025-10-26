from aws_cdk import Stack, SecretValue
from constructs import Construct
from aws_cdk.pipelines import (
    CodePipeline,
    CodePipelineSource,
    ShellStep,
    CodeBuildStep
)
from aws_cdk.aws_codepipeline import PipelineType
from aws_cdk.aws_codebuild import (
    BuildEnvironment,
    LinuxBuildImage,
    ComputeType
)
from cdk_canary_pipeline.deploy_stage import DeployStage
import json
import os

class PipelineStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, config: dict, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        environment = self.node.try_get_context("environment")
        if not environment:
            environment = config["environment"]  # Use environment from config as fallback

        # Use the provided config instead of loading it
        self.context = config

        # GitHub Repository Integration
        # Using AWS CodeConnections (formerly CodeStar Connections) - AWS RECOMMENDED BEST PRACTICE
        connection_arn = self.context["repository"]["connection_arn"]
        
        # Replace placeholder with actual environment variable value
        if connection_arn == "GITHUB_CONNECTION_ARN":
            import os
            connection_arn = os.environ.get("GITHUB_CONNECTION_ARN")
            if not connection_arn:
                raise ValueError("GITHUB_CONNECTION_ARN environment variable not set")
        
        self.source_stage = CodePipelineSource.connection(
            repo_string=self.context["repository"]["name"],  # format: "owner/repo-name"
            branch=self.context["repository"]["branch"],     # e.g., "main"
            connection_arn=connection_arn  # Resolved from environment variable
        )

        # Create dynamic pipeline name with environment suffix
        pipeline_name = f"{self.context['pipeline']['name']}-{self.context['environment']}"

        pipeline = CodePipeline(self, "Pipeline",
            pipeline_name = pipeline_name,
            pipeline_type = PipelineType.V2,
            synth = ShellStep(
                "Synth",
                input = self.source_stage,
                env={
                    "ENV_TYPE" : environment
                },
                install_commands=[
                    "npm install -g aws-cdk",
                    "pip3 install -r requirements.txt",
                    "pip3 install -r requirements-dev.txt",
                    "ACCOUNT=$(aws sts get-caller-identity | jq -r .Account)"
                    ],
                commands=[
                    "cdk synth -c account=$ACCOUNT -c environment=$ENV_TYPE"
                    ],
            )
        )

        quality_steps = self.create_code_quality_steps()

        pipeline.add_stage(
            DeployStage(
                scope = self,
                construct_id = self.context["environment"].upper(),  # Use environment from config
                environment = self.context["environment"],  # Use environment from config
                config = self.context  # Pass the loaded environment config
            ),
            pre = quality_steps
        )

    def create_code_quality_steps(self):
        steps = []

        environment = BuildEnvironment(
            build_image = LinuxBuildImage.STANDARD_7_0,
            compute_type = ComputeType.SMALL,
            privileged = True
        )

        steps.append(
            CodeBuildStep(
                "GitSecrets",
                input=self.source_stage,
                build_environment = environment,
                project_name = "cdk-pipelines-git-secrets",
                install_commands = [
                    "SECRETS_FOLDER=git-secrets",
                    "mkdir $SECRETS_FOLDER",
                    "git clone --quiet https://github.com/awslabs/git-secrets.git $SECRETS_FOLDER",
                    "cd $SECRETS_FOLDER",
                    "make install",
                    "cd .. && rm -rf $SECRETS_FOLDER"
                ],
                commands = [
                    "git secrets --register-aws",
                    "git secrets --scan",
                    "echo No vulnerabilites detected. Have a really nice day!"
                ]
            )
        )

        return steps
