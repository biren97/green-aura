"""
Validator Utility Module
Provides validation utilities for common data types
"""
from typing import Any, Optional, Pattern
import re
from abc import ABC, abstractmethod


class ValidationError(Exception):
    """Custom validation error"""
    pass


class Validator(ABC):
    """Abstract base validator"""

    @abstractmethod
    def validate(self, value: Any) -> bool:
        """Validate value"""
        pass


class EmailValidator(Validator):
    """Email validation"""

    EMAIL_PATTERN: Pattern = re.compile(
        r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    )

    def validate(self, value: Any) -> bool:
        """Validate email format"""
        if not isinstance(value, str):
            return False
        return bool(self.EMAIL_PATTERN.match(value))


class PhoneValidator(Validator):
    """Phone number validation"""

    PHONE_PATTERN: Pattern = re.compile(r'^\+?1?\d{9,15}$')

    def validate(self, value: Any) -> bool:
        """Validate phone format"""
        if not isinstance(value, str):
            return False
        # Remove spaces and hyphens
        cleaned = value.replace(" ", "").replace("-", "")
        return bool(self.PHONE_PATTERN.match(cleaned))


class URLValidator(Validator):
    """URL validation"""

    URL_PATTERN: Pattern = re.compile(
        r'^https?://(?:www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b(?:[-a-zA-Z0-9()@:%_\+.~#?&/=]*)$'
    )

    def validate(self, value: Any) -> bool:
        """Validate URL format"""
        if not isinstance(value, str):
            return False
        return bool(self.URL_PATTERN.match(value))


class DataValidator:
    """Main validation utility"""

    email_validator = EmailValidator()
    phone_validator = PhoneValidator()
    url_validator = URLValidator()

    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email"""
        return DataValidator.email_validator.validate(email)

    @staticmethod
    def validate_phone(phone: str) -> bool:
        """Validate phone"""
        return DataValidator.phone_validator.validate(phone)

    @staticmethod
    def validate_url(url: str) -> bool:
        """Validate URL"""
        return DataValidator.url_validator.validate(url)

    @staticmethod
    def validate_required_fields(data: dict, required_fields: list) -> bool:
        """Validate required fields exist in data"""
        return all(field in data and data[field] is not None for field in required_fields)

    @staticmethod
    def validate_string_length(value: str, min_length: int = 0, max_length: Optional[int] = None) -> bool:
        """Validate string length"""
        if not isinstance(value, str):
            return False
        if len(value) < min_length:
            return False
        if max_length and len(value) > max_length:
            return False
        return True
