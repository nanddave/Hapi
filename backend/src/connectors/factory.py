"""
Connector factory for creating connector instances.
"""

from typing import Optional, Dict, Any
from loguru import logger

from .base import BaseConnector, ConnectorType
from .registry import ConnectorRegistry
from src.utils.encryption import decrypt_credentials


class ConnectorFactory:
    """Factory for creating connector instances."""

    @staticmethod
    def create_connector(
        connector_type: ConnectorType,
        user_id: str,
        encrypted_credentials: str
    ) -> Optional[BaseConnector]:
        """
        Create a connector instance.

        Args:
            connector_type: Type of connector to create
            user_id: User's UUID as string
            encrypted_credentials: Encrypted credentials string

        Returns:
            Connector instance or None if creation fails
        """
        # Get connector class from registry
        connector_class = ConnectorRegistry.get(connector_type)

        if not connector_class:
            logger.error(f"Connector type not registered: {connector_type.value}")
            return None

        try:
            # Decrypt credentials
            credentials = decrypt_credentials(encrypted_credentials)

            # Create connector instance
            connector = connector_class(user_id=user_id, credentials=credentials)

            logger.info(f"Created connector: {connector_type.value} for user {user_id}")
            return connector

        except Exception as e:
            logger.error(f"Failed to create connector {connector_type.value}: {e}")
            return None

    @staticmethod
    def create_connector_from_string(
        connector_type_str: str,
        user_id: str,
        encrypted_credentials: str
    ) -> Optional[BaseConnector]:
        """
        Create a connector instance from type string.

        Args:
            connector_type_str: Type of connector as string
            user_id: User's UUID as string
            encrypted_credentials: Encrypted credentials string

        Returns:
            Connector instance or None if creation fails
        """
        try:
            connector_type = ConnectorType(connector_type_str)
            return ConnectorFactory.create_connector(
                connector_type, user_id, encrypted_credentials
            )
        except ValueError:
            logger.error(f"Invalid connector type string: {connector_type_str}")
            return None

    @staticmethod
    def create_connector_from_dict(
        connector_type: ConnectorType,
        user_id: str,
        credentials_dict: Dict[str, Any]
    ) -> Optional[BaseConnector]:
        """
        Create a connector instance from decrypted credentials dictionary.

        Args:
            connector_type: Type of connector to create
            user_id: User's UUID as string
            credentials_dict: Decrypted credentials dictionary

        Returns:
            Connector instance or None if creation fails
        """
        # Get connector class from registry
        connector_class = ConnectorRegistry.get(connector_type)

        if not connector_class:
            logger.error(f"Connector type not registered: {connector_type.value}")
            return None

        try:
            # Create connector instance directly with dict
            connector = connector_class(user_id=user_id, credentials=credentials_dict)

            logger.info(f"Created connector from dict: {connector_type.value} for user {user_id}")
            return connector

        except Exception as e:
            logger.error(f"Failed to create connector {connector_type.value}: {e}")
            return None
