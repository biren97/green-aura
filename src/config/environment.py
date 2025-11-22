"""
Environment Configuration Module
Handles environment-specific settings following SOLID principles
"""
from enum import Enum
from dataclasses import dataclass
from typing import Dict, Optional


class Environment(Enum):
    """Environment enumeration"""
    DEV = "dev"
    STAGING = "staging"
    PROD = "prod"


@dataclass
class EnvironmentConfig:
    """Environment configuration data class"""
    name: str
    region: str
    stage: Environment
    lambda_memory: int = 256
    lambda_timeout: int = 60
    enable_xray: bool = False
    log_retention_days: int = 7
    enable_detailed_monitoring: bool = False

    def __post_init__(self):
        """Apply environment-specific defaults"""
        if self.stage == Environment.PROD:
            self.enable_xray = True
            self.log_retention_days = 30
            self.enable_detailed_monitoring = True
            self.lambda_memory = 512

    @property
    def stack_prefix(self) -> str:
        """Return stack prefix for naming"""
        return f"{self.name}-{self.stage.value}"


class ConfigFactory:
    """Factory for creating environment configurations"""

    @staticmethod
    def get_config(stage: str, name: str = "black-aura", region: str = "us-east-1") -> EnvironmentConfig:
        """Get configuration for specified stage"""
        env_stage = Environment(stage.lower())
        return EnvironmentConfig(
            name=name,
            region=region,
            stage=env_stage
        )


# Global config instance
_config: Optional[EnvironmentConfig] = None


def get_config() -> EnvironmentConfig:
    """Get current configuration (set by CDK app)"""
    if _config is None:
        raise RuntimeError("Configuration not initialized. Call set_config first.")
    return _config


def set_config(config: EnvironmentConfig) -> None:
    """Set global configuration"""
    global _config
    _config = config
