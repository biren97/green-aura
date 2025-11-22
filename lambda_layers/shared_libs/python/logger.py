"""Logger module for Lambda layers"""
import json
import logging
from typing import Any, Dict, Optional
from datetime import datetime


class StructuredLogger:
    """Structured logging utility for Lambda functions"""

    def __init__(self, name: str, log_level: str = "INFO"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(log_level)

        # Console handler
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            handler.setLevel(log_level)
            self.logger.addHandler(handler)

    def _format_message(
        self,
        message: str,
        level: str,
        metadata: Optional[Dict[str, Any]] = None,
        error: Optional[Exception] = None
    ) -> str:
        """Format log message as JSON"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": level,
            "message": message,
            "metadata": metadata or {},
        }

        if error:
            log_entry["error"] = {
                "type": error.__class__.__name__,
                "message": str(error),
            }

        return json.dumps(log_entry)

    def info(self, message: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        """Log info level"""
        self.logger.info(self._format_message(message, "INFO", metadata))

    def error(
        self,
        message: str,
        error: Optional[Exception] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log error level"""
        self.logger.error(self._format_message(message, "ERROR", metadata, error))

    def warning(self, message: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        """Log warning level"""
        self.logger.warning(self._format_message(message, "WARNING", metadata))

    def debug(self, message: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        """Log debug level"""
        self.logger.debug(self._format_message(message, "DEBUG", metadata))
