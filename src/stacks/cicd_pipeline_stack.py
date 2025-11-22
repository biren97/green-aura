"""
CI/CD Pipeline Stack
Manages GitHub integration, CodePipeline, CodeBuild, and CodeDeploy
"""
from aws_cdk import (
    aws_codepipeline as codepipeline,
    aws_codepipeline_actions as cpactions,
    aws_codebuild as codebuild,
    aws_iam as iam,
    SecretValue,
)
from src.constructs.base_stack import BaseStack
from src.config.environment import EnvironmentConfig
from constructs import Construct


class CICDPipelineStack(BaseStack):
    """Stack for CI/CD pipeline with GitHub integration"""

    def __init__(
        self,
        scope: Construct,
        config: EnvironmentConfig,
        github_repo: str = "your-username/backend-black-aura",
        github_branch: str = "main",
        **kwargs
    ):
        super().__init__(
            scope,
            "CICDPipelineStack",
            config,
            description="Stack for CI/CD pipeline with GitHub, CodeBuild, and CodeDeploy",
            **kwargs
        )

        self.github_repo = github_repo
        self.github_branch = github_branch

        # Create pipeline
        self.pipeline = self._create_pipeline()

    def _create_pipeline(self) -> codepipeline.Pipeline:
        """Create CodePipeline"""
        pipeline = codepipeline.Pipeline(
            self,
            "Pipeline",
            pipeline_name=self.get_stack_name("pipeline"),
            enable_key_rotation=True
        )

        # Source stage
        source_output = codepipeline.Artifact("SourceOutput")
        source_action = cpactions.GitHubSourceAction(
            action_name="GitHubSource",
            owner=self.github_repo.split("/")[0],
            repo=self.github_repo.split("/")[1],
            branch=self.github_branch,
            output=source_output,
            oauth_token=SecretValue.secrets_manager("github-token"),
            trigger=cpactions.GitHubTrigger.WEBHOOK
        )

        pipeline.add_stage(
            stage_name="Source",
            actions=[source_action]
        )

        # Build stage
        build_output = codepipeline.Artifact("BuildOutput")
        build_action = cpactions.CodeBuildAction(
            action_name="Build",
            project=self._create_build_project(source_output),
            input=source_output,
            outputs=[build_output]
        )

        pipeline.add_stage(
            stage_name="Build",
            actions=[build_action]
        )

        # Deploy stage
        deploy_action = cpactions.CloudFormationCreateUpdateStackAction(
            action_name="Deploy",
            stack_name=self.get_stack_name("deploy-stack"),
            template_path=build_output.at_path("template.yaml"),
            admin_permissions=True,
            capabilities=[
                iam.CloudFormationCapabilities.AUTO_EXPAND,
                iam.CloudFormationCapabilities.NAMED_IAM
            ]
        )

        pipeline.add_stage(
            stage_name="Deploy",
            actions=[deploy_action]
        )

        self.export_value("PipelineArn", pipeline.pipeline_arn)
        self.export_value("PipelineName", pipeline.pipeline_name)

        return pipeline

    def _create_build_project(self, source_artifact: codepipeline.Artifact) -> codebuild.PipelineProject:
        """Create CodeBuild project"""
        build_project = codebuild.PipelineProject(
            self,
            "BuildProject",
            project_name=self.get_stack_name("build-project"),
            build_spec=codebuild.BuildSpec.from_object({
                "version": "0.2",
                "phases": {
                    "install": {
                        "runtime-versions": {
                            "python": "3.11",
                            "nodejs": "18"
                        },
                        "commands": [
                            "npm install -g aws-cdk",
                            "pip install -r requirements.txt",
                            "pip install pytest black flake8"
                        ]
                    },
                    "pre_build": {
                        "commands": [
                            "echo 'Running tests...'",
                            "pytest tests/ -v",
                            "echo 'Running linters...'",
                            "black --check src/",
                            "flake8 src/"
                        ]
                    },
                    "build": {
                        "commands": [
                            "echo 'Building CDK application...'",
                            "cdk synth",
                            "cp cdk.out/template.yaml ./template.yaml"
                        ]
                    }
                },
                "artifacts": {
                    "files": ["template.yaml"]
                }
            }),
            environment=codebuild.BuildEnvironment(
                build_image=codebuild.LinuxBuildImage.STANDARD_7_0,
                privileged=True
            ),
            environment_variables={
                "AWS_ACCOUNT_ID": codebuild.BuildEnvironmentVariable(
                    value=self.account
                ),
                "AWS_DEFAULT_REGION": codebuild.BuildEnvironmentVariable(
                    value=self.region
                ),
                "ENVIRONMENT": codebuild.BuildEnvironmentVariable(
                    value=self.config.stage.value
                )
            }
        )

        return build_project
