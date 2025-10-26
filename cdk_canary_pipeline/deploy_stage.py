from aws_cdk import Stage, Environment
from constructs import Construct
from cdk_canary_pipeline.cdk_canary_pipeline_stack import CdkCanaryPipelineStack

class DeployStage(Stage):

    def __init__(self, scope: Construct, construct_id: str, environment: str, config: dict, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)
        
        # Use the provided config instead of loading it
        environment_config = config
        
        # Extract configuration
        prefix = scope.node.try_get_context("prefix")  # Get prefix from parent scope
        stack_name = f'{prefix}-stack-{environment}'
        tags = environment_config.get("tags", {})

        self.stack = CdkCanaryPipelineStack(
            self,
            stack_name,
            env = Environment(
                account = self.account,
                region = environment_config["region"]  # Use region from config
            ),
            config=environment_config,  # Pass the loaded config
            tags=tags
        )
