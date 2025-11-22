"""DynamoDB utilities module for Lambda layers"""
from typing import Any, Dict, Optional, List
import boto3
from botocore.exceptions import ClientError


class DynamoDBService:
    """DynamoDB service wrapper"""

    def __init__(self, table_name: str):
        self.dynamodb = boto3.resource('dynamodb')
        self.table = self.dynamodb.Table(table_name)
        self.table_name = table_name

    def put_item(self, item: Dict[str, Any]) -> bool:
        """Put item into table"""
        try:
            self.table.put_item(Item=item)
            return True
        except ClientError as e:
            raise Exception(f"Error putting item: {str(e)}")

    def get_item(self, key: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Get item from table"""
        try:
            response = self.table.get_item(Key=key)
            return response.get('Item')
        except ClientError as e:
            raise Exception(f"Error getting item: {str(e)}")

    def update_item(self, key: Dict[str, Any], update_expression: str, expression_attribute_values: Dict) -> bool:
        """Update item in table"""
        try:
            self.table.update_item(
                Key=key,
                UpdateExpression=update_expression,
                ExpressionAttributeValues=expression_attribute_values
            )
            return True
        except ClientError as e:
            raise Exception(f"Error updating item: {str(e)}")

    def delete_item(self, key: Dict[str, Any]) -> bool:
        """Delete item from table"""
        try:
            self.table.delete_item(Key=key)
            return True
        except ClientError as e:
            raise Exception(f"Error deleting item: {str(e)}")

    def query(self, key_condition_expression: str, expression_attribute_values: Dict) -> List[Dict]:
        """Query items from table"""
        try:
            response = self.table.query(
                KeyConditionExpression=key_condition_expression,
                ExpressionAttributeValues=expression_attribute_values
            )
            return response.get('Items', [])
        except ClientError as e:
            raise Exception(f"Error querying items: {str(e)}")

    def scan(self) -> List[Dict]:
        """Scan all items from table"""
        try:
            response = self.table.scan()
            return response.get('Items', [])
        except ClientError as e:
            raise Exception(f"Error scanning items: {str(e)}")
