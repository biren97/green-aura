"""
Layer Configuration Module
Manages layer definitions and versions
"""
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class LayerConfig:
    """Configuration for a Lambda layer"""
    name: str
    description: str
    directories: List[str]  # Directories containing layer code
    runtime: str = "python3.11"
    compatible_runtimes: List[str] = None
    version: Optional[str] = None

    def __post_init__(self):
        if self.compatible_runtimes is None:
            self.compatible_runtimes = ["python3.11", "python3.12"]

    @property
    def layer_id(self) -> str:
        """Unique layer identifier"""
        return f"{self.name}-layer"


class LayerRegistry:
    """Registry for all application layers"""

    # Shared utilities layer - logging, validation, config
    SHARED_LIBS = LayerConfig(
        name="shared-libs",
        description="Shared utility libraries for all Lambda functions",
        directories=["shared_libs"],
        version="1.0.0"
    )

    # Database layer - DynamoDB helpers
    DATABASE = LayerConfig(
        name="database",
        description="Database utilities and helpers for DynamoDB",
        directories=["database"],
        version="1.0.0"
    )

    # Authentication layer - Cognito helpers
    AUTH = LayerConfig(
        name="auth",
        description="Authentication and authorization utilities",
        directories=["auth"],
        version="1.0.0"
    )

    # Messaging layer - SNS helpers
    MESSAGING = LayerConfig(
        name="messaging",
        description="Messaging utilities for SNS integration",
        directories=["messaging"],
        version="1.0.0"
    )

    @classmethod
    def get_all_layers(cls) -> List[LayerConfig]:
        """Get all configured layers"""
        return [
            cls.SHARED_LIBS,
            cls.DATABASE,
            cls.AUTH,
            cls.MESSAGING
        ]

    @classmethod
    def get_layer(cls, name: str) -> Optional[LayerConfig]:
        """Get specific layer by name"""
        for layer in cls.get_all_layers():
            if layer.name == name:
                return layer
        return None
