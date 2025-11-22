"""Response utility module for Lambda layers"""
from typing import Any, Dict, Optional
import json


class LambdaResponse:
    """Lambda HTTP response builder"""

    @staticmethod
    def success(
        data: Any,
        status_code: int = 200,
        headers: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Build success response"""
        response_headers = {
            "Content-Type": "application/json",
            **(headers or {})
        }

        return {
            "statusCode": status_code,
            "headers": response_headers,
            "body": json.dumps({
                "success": True,
                "data": data
            })
        }

    @staticmethod
    def error(
        message: str,
        error_code: str = "ERROR",
        status_code: int = 400,
        headers: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Build error response"""
        response_headers = {
            "Content-Type": "application/json",
            **(headers or {})
        }

        return {
            "statusCode": status_code,
            "headers": response_headers,
            "body": json.dumps({
                "success": False,
                "error": error_code,
                "message": message
            })
        }
