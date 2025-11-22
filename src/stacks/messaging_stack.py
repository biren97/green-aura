"""
Messaging Stack
Manages SNS topics for application messaging
"""
from src.constructs.base_stack import BaseStack
from src.constructs.sns import SNSTopic
from src.config.environment import EnvironmentConfig
from constructs import Construct


class MessagingStack(BaseStack):
    """Stack for managing SNS messaging"""

    def __init__(self, scope: Construct, config: EnvironmentConfig, **kwargs):
        super().__init__(
            scope,
            "MessagingStack",
            config,
            description="Stack for SNS topics and messaging resources",
            **kwargs
        )

        # Notifications topic
        self.notifications_topic = SNSTopic(
            self,
            "NotificationsTopic",
            topic_name=self.get_stack_name("notifications"),
            display_name="Application Notifications"
        )

        self.export_value("NotificationsTopicArn", self.notifications_topic.topic_arn)
        self.export_value("NotificationsTopicName", self.notifications_topic.topic_name_prop)

        # User events topic
        self.user_events_topic = SNSTopic(
            self,
            "UserEventsTopic",
            topic_name=self.get_stack_name("user-events"),
            display_name="User Events"
        )

        self.export_value("UserEventsTopicArn", self.user_events_topic.topic_arn)
        self.export_value("UserEventsTopicName", self.user_events_topic.topic_name_prop)

        # System alerts topic
        self.alerts_topic = SNSTopic(
            self,
            "AlertsTopic",
            topic_name=self.get_stack_name("alerts"),
            display_name="System Alerts"
        )

        self.export_value("AlertsTopicArn", self.alerts_topic.topic_arn)
        self.export_value("AlertsTopicName", self.alerts_topic.topic_name_prop)
