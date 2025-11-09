"""
Connector registry for managing available connectors.
"""

from typing import Dict, Type, Optional, List
from loguru import logger

from .base import BaseConnector, ConnectorType


class ConnectorRegistry:
    """Registry for connector classes."""

    _connectors: Dict[ConnectorType, Type[BaseConnector]] = {}

    @classmethod
    def register(cls, connector_type: ConnectorType, connector_class: Type[BaseConnector]):
        """
        Register a connector class.

        Args:
            connector_type: Type of connector
            connector_class: Connector class (must inherit from BaseConnector)
        """
        if not issubclass(connector_class, BaseConnector):
            raise TypeError(f"Connector class must inherit from BaseConnector")

        cls._connectors[connector_type] = connector_class
        logger.info(f"Registered connector: {connector_type.value}")

    @classmethod
    def get(cls, connector_type: ConnectorType) -> Optional[Type[BaseConnector]]:
        """
        Get connector class by type.

        Args:
            connector_type: Type of connector

        Returns:
            Connector class or None if not found
        """
        return cls._connectors.get(connector_type)

    @classmethod
    def get_by_string(cls, connector_type_str: str) -> Optional[Type[BaseConnector]]:
        """
        Get connector class by type string.

        Args:
            connector_type_str: Type of connector as string

        Returns:
            Connector class or None if not found
        """
        try:
            connector_type = ConnectorType(connector_type_str)
            return cls.get(connector_type)
        except ValueError:
            logger.warning(f"Invalid connector type: {connector_type_str}")
            return None

    @classmethod
    def is_registered(cls, connector_type: ConnectorType) -> bool:
        """
        Check if a connector type is registered.

        Args:
            connector_type: Type of connector

        Returns:
            True if registered
        """
        return connector_type in cls._connectors

    @classmethod
    def get_all_types(cls) -> List[ConnectorType]:
        """
        Get all registered connector types.

        Returns:
            List of connector types
        """
        return list(cls._connectors.keys())

    @classmethod
    def get_all_info(cls) -> List[Dict]:
        """
        Get information about all registered connectors.

        Returns:
            List of connector info dictionaries
        """
        info_list = []

        for connector_type, connector_class in cls._connectors.items():
            # Create temporary instance to get metadata
            # We'll need dummy credentials, so we'll extract from class attributes instead
            info_list.append({
                "type": connector_type.value,
                "display_name": connector_class.__name__,
                "requires_oauth": getattr(connector_class, '_requires_oauth', False),
            })

        return info_list

    @classmethod
    def clear(cls):
        """Clear all registered connectors (useful for testing)."""
        cls._connectors.clear()
        logger.info("Connector registry cleared")


# Decorator for easy connector registration
def register_connector(connector_type: ConnectorType):
    """
    Decorator to register a connector class.

    Usage:
        @register_connector(ConnectorType.GMAIL)
        class GmailConnector(BaseConnector):
            ...
    """
    def decorator(connector_class: Type[BaseConnector]):
        ConnectorRegistry.register(connector_type, connector_class)
        return connector_class
    return decorator
