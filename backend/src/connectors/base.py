"""
Base classes for connectors and actions.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from datetime import datetime
from loguru import logger


class ConnectorType(str, Enum):
    """Supported connector types."""
    GMAIL = "gmail"
    SLACK = "slack"
    SHEETS = "sheets"
    POSTGRESQL = "postgresql"
    SUPABASE = "supabase"


class ConnectorStatus(str, Enum):
    """Connector status values."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    AUTH_FAILED = "auth_failed"


class ActionParameter:
    """Represents an action parameter definition."""

    def __init__(
        self,
        name: str,
        param_type: str,
        required: bool = False,
        description: str = "",
        default: Any = None,
        example: Any = None
    ):
        self.name = name
        self.param_type = param_type  # 'string', 'number', 'boolean', 'array', 'object'
        self.required = required
        self.description = description
        self.default = default
        self.example = example

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "name": self.name,
            "type": self.param_type,
            "required": self.required,
            "description": self.description,
            "default": self.default,
            "example": self.example,
        }


class BaseAction(ABC):
    """Base class for all connector actions."""

    def __init__(self, connector: 'BaseConnector'):
        self.connector = connector

    @property
    @abstractmethod
    def name(self) -> str:
        """Action name (e.g., 'send_email')."""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Action description."""
        pass

    @property
    @abstractmethod
    def parameters(self) -> List[ActionParameter]:
        """List of action parameters."""
        pass

    @abstractmethod
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the action with given parameters.

        Args:
            params: Action parameters

        Returns:
            Action result as dictionary

        Raises:
            ValueError: If parameters are invalid
            Exception: If action execution fails
        """
        pass

    def validate_parameters(self, params: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """
        Validate action parameters.

        Args:
            params: Parameters to validate

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check required parameters
        for param_def in self.parameters:
            if param_def.required and param_def.name not in params:
                return False, f"Missing required parameter: {param_def.name}"

        # Check parameter types (basic validation)
        for param_name, param_value in params.items():
            param_def = next((p for p in self.parameters if p.name == param_name), None)
            if not param_def:
                logger.warning(f"Unknown parameter: {param_name}")
                continue

            # Type validation
            if param_def.param_type == "string" and not isinstance(param_value, str):
                return False, f"Parameter '{param_name}' must be a string"
            elif param_def.param_type == "number" and not isinstance(param_value, (int, float)):
                return False, f"Parameter '{param_name}' must be a number"
            elif param_def.param_type == "boolean" and not isinstance(param_value, bool):
                return False, f"Parameter '{param_name}' must be a boolean"
            elif param_def.param_type == "array" and not isinstance(param_value, list):
                return False, f"Parameter '{param_name}' must be an array"
            elif param_def.param_type == "object" and not isinstance(param_value, dict):
                return False, f"Parameter '{param_name}' must be an object"

        return True, None

    def get_parameter_info(self) -> List[Dict]:
        """Get parameter information as list of dictionaries."""
        return [param.to_dict() for param in self.parameters]


class BaseConnector(ABC):
    """Base class for all connectors."""

    def __init__(self, user_id: str, credentials: Dict[str, Any]):
        """
        Initialize connector.

        Args:
            user_id: User's UUID as string
            credentials: Decrypted credentials dictionary
        """
        self.user_id = user_id
        self.credentials = credentials
        self.is_connected = False
        self.last_error: Optional[str] = None
        self._actions: Dict[str, BaseAction] = {}
        self._initialize_actions()

    @property
    @abstractmethod
    def connector_type(self) -> ConnectorType:
        """Connector type identifier."""
        pass

    @property
    @abstractmethod
    def display_name(self) -> str:
        """Human-readable connector name."""
        pass

    @property
    @abstractmethod
    def requires_oauth(self) -> bool:
        """Whether this connector requires OAuth authentication."""
        pass

    @abstractmethod
    def _initialize_actions(self):
        """
        Initialize and register all actions for this connector.

        Should populate self._actions dictionary.
        """
        pass

    @abstractmethod
    async def connect(self) -> Tuple[bool, Optional[str]]:
        """
        Establish connection to the service.

        Returns:
            Tuple of (success, error_message)
        """
        pass

    @abstractmethod
    async def disconnect(self) -> bool:
        """
        Disconnect from the service.

        Returns:
            True if successful
        """
        pass

    @abstractmethod
    async def test_connection(self) -> Tuple[bool, Optional[str]]:
        """
        Test if the connection is valid.

        Returns:
            Tuple of (is_valid, error_message)
        """
        pass

    async def refresh_credentials(self) -> Tuple[bool, Optional[Dict]]:
        """
        Refresh credentials (for OAuth connectors).

        Returns:
            Tuple of (success, new_credentials_dict)
            Returns (False, None) if not applicable or failed
        """
        # Default implementation - override for OAuth connectors
        return False, None

    def get_actions(self) -> List[str]:
        """Get list of available action names."""
        return list(self._actions.keys())

    def get_action(self, action_name: str) -> Optional[BaseAction]:
        """
        Get action instance by name.

        Args:
            action_name: Name of the action

        Returns:
            Action instance or None
        """
        return self._actions.get(action_name)

    def get_action_info(self, action_name: str) -> Optional[Dict]:
        """
        Get action information including parameters.

        Args:
            action_name: Name of the action

        Returns:
            Action info dictionary or None
        """
        action = self.get_action(action_name)
        if not action:
            return None

        return {
            "name": action.name,
            "description": action.description,
            "parameters": action.get_parameter_info(),
        }

    def get_all_actions_info(self) -> List[Dict]:
        """Get information for all actions."""
        return [
            self.get_action_info(action_name)
            for action_name in self.get_actions()
        ]

    async def execute_action(
        self,
        action_name: str,
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute an action with given parameters.

        Args:
            action_name: Name of the action to execute
            params: Action parameters

        Returns:
            Action result

        Raises:
            ValueError: If action not found or parameters invalid
            Exception: If action execution fails
        """
        action = self.get_action(action_name)
        if not action:
            raise ValueError(f"Action '{action_name}' not found for connector '{self.connector_type}'")

        # Validate parameters
        is_valid, error_msg = action.validate_parameters(params)
        if not is_valid:
            raise ValueError(f"Parameter validation failed: {error_msg}")

        # Execute action
        logger.info(f"Executing action '{action_name}' for connector '{self.connector_type}'")

        try:
            result = await action.execute(params)
            logger.info(f"Action '{action_name}' executed successfully")
            return result
        except Exception as e:
            logger.error(f"Action '{action_name}' failed: {e}")
            self.last_error = str(e)
            raise

    def get_status(self) -> Dict[str, Any]:
        """
        Get current connector status.

        Returns:
            Status dictionary
        """
        return {
            "connector_type": self.connector_type.value,
            "display_name": self.display_name,
            "is_connected": self.is_connected,
            "requires_oauth": self.requires_oauth,
            "available_actions": self.get_actions(),
            "last_error": self.last_error,
        }
