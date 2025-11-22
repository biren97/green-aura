"""Unit tests for configuration module"""
import pytest
from src.config.environment import EnvironmentConfig, Environment, ConfigFactory


def test_environment_config_dev():
    """Test DEV environment configuration"""
    config = ConfigFactory.get_config("dev")
    assert config.stage == Environment.DEV
    assert config.lambda_timeout == 60
    assert config.enable_xray is False
    assert config.log_retention_days == 7


def test_environment_config_prod():
    """Test PROD environment configuration"""
    config = ConfigFactory.get_config("prod")
    assert config.stage == Environment.PROD
    assert config.enable_xray is True
    assert config.log_retention_days == 30
    assert config.lambda_memory == 512


def test_stack_prefix():
    """Test stack prefix generation"""
    config = ConfigFactory.get_config("dev", "test-app")
    assert config.stack_prefix == "test-app-dev"


def test_config_factory():
    """Test configuration factory"""
    config = ConfigFactory.get_config("staging", "my-app", "us-west-2")
    assert config.name == "my-app"
    assert config.region == "us-west-2"
    assert config.stage == Environment.STAGING
