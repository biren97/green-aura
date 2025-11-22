"""
SNS Construct
Reusable SNS topic construct for messaging
"""
from aws_cdk import (
    aws_sns as sns,
    RemovalPolicy,
)
from constructs import Construct
from typing import Optional


class SNSTopic(Construct):
    """Reusable SNS topic construct"""

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        topic_name: str,
        display_name: str = "",
        removal_policy: RemovalPolicy = RemovalPolicy.DESTROY,
        fifo: bool = False,
        **kwargs
    ):
        super().__init__(scope, construct_id)

        # Create topic
        self.topic = sns.Topic(
            self,
            "Topic",
            topic_name=topic_name,
            display_name=display_name or topic_name,
            fifo=fifo,
            **kwargs
        )

    def grant_publish(self, grantable) -> None:
        """Grant publish permissions"""
        self.topic.grant_publish(grantable)

    def grant_subscribe(self, grantable) -> None:
        """Grant subscribe permissions"""
        self.topic.grant_subscribe(grantable)

    @property
    def topic_arn(self) -> str:
        """Get topic ARN"""
        return self.topic.topic_arn

    @property
    def topic_name_prop(self) -> str:
        """Get topic name"""
        return self.topic.topic_name
