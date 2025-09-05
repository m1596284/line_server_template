import json
from typing import Optional, Dict, Any, Union
from sqlalchemy.orm import Session
from ..models.function_log import FunctionLog


class FunctionLogRepository:
    """
    Function execution log Repository - Responsible for data persistence
    """

    def __init__(self, db: Session):
        self.db = db

    def _make_json_serializable(self, obj):
        """Convert object to JSON serializable format"""
        if hasattr(obj, '__dict__'):
            # If it's an object, convert to dictionary
            result = {}
            for key, value in obj.__dict__.items():
                if not key.startswith('_'):  # Ignore private attributes
                    result[key] = self._make_json_serializable(value)
            return result
        elif isinstance(obj, dict):
            return {key: self._make_json_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, (list, tuple)):
            return [self._make_json_serializable(item) for item in obj]
        elif isinstance(obj, (str, int, float, bool, type(None))):
            return obj
        else:
            # For other types, try to convert to string
            return str(obj)

    async def create_function_log(self, message_record_id: Optional[int], function_name: str, execution_result: Union[Dict[str, Any], str], success: bool) -> FunctionLog:
        """Record function execution result"""
        if isinstance(execution_result, dict):
            execution_result = self._make_json_serializable(execution_result)

        function_log = FunctionLog(message_record_id=message_record_id, function_name=function_name, execution_result=execution_result, success=success)

        self.db.add(function_log)
        self.db.commit()
        self.db.refresh(function_log)

        return function_log
