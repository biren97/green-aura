"""Unit tests for validator module"""
import pytest
from src.utils.validator import (
    DataValidator,
    EmailValidator,
    PhoneValidator,
    URLValidator,
    ValidationError
)


def test_validate_email_valid():
    """Test valid email validation"""
    assert DataValidator.validate_email("user@example.com") is True
    assert DataValidator.validate_email("test.user+tag@example.co.uk") is True


def test_validate_email_invalid():
    """Test invalid email validation"""
    assert DataValidator.validate_email("invalid.email") is False
    assert DataValidator.validate_email("@example.com") is False
    assert DataValidator.validate_email("user@") is False


def test_validate_phone_valid():
    """Test valid phone validation"""
    assert DataValidator.validate_phone("1234567890") is True
    assert DataValidator.validate_phone("+11234567890") is True
    assert DataValidator.validate_phone("+44 1234 567890") is True


def test_validate_required_fields():
    """Test required fields validation"""
    data = {"name": "John", "email": "john@example.com"}
    assert DataValidator.validate_required_fields(data, ["name", "email"]) is True
    assert DataValidator.validate_required_fields(data, ["name", "email", "phone"]) is False


def test_validate_string_length():
    """Test string length validation"""
    assert DataValidator.validate_string_length("hello", min_length=3) is True
    assert DataValidator.validate_string_length("hi", min_length=3) is False
    assert DataValidator.validate_string_length("hello", min_length=3, max_length=10) is True
    assert DataValidator.validate_string_length("hello world", min_length=3, max_length=10) is False
