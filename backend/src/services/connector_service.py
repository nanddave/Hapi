"""
Connector service for managing user connectors.
"""

from typing import Optional, List, Dict, Any, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from loguru import logger
import uuid

from src.models.connector import Connector
from src.models.action import ConnectorAction
from src.connectors.base import ConnectorType, ConnectorStatus
from src.connectors.factory import ConnectorFactory
from src.utils.encryption import encrypt_credentials, decrypt_credentials


class ConnectorService:
    """Service class for connector operations."""

    @staticmethod
    def create_connector(
        db: Session,
        user_id: str,
        connector_type: str,
        credentials: Dict[str, Any]
    ) -> Tuple[Optional[Connector], Optional[str]]:
        """
        Create and save a new connector for a user.

        Args:
            db: Database session
            user_id: User's UUID as string
            connector_type: Type of connector (gmail, slack, etc.)
            credentials: Credentials dictionary

        Returns:
            Tuple of (Connector object, error message)
        """
        try:
            # Validate connector type
            try:
                conn_type = ConnectorType(connector_type)
            except ValueError:
                return None, f"Invalid connector type: {connector_type}"

            # Check if connector already exists for this user
            existing = db.query(Connector).filter(
                Connector.user_id == uuid.UUID(user_id),
                Connector.connector_type == connector_type
            ).first()

            if existing:
                return None, f"Connector '{connector_type}' already exists for this user"

            # Encrypt credentials
            encrypted_creds = encrypt_credentials(credentials)

            # Create connector record
            connector = Connector(
                id=uuid.uuid4(),
                user_id=uuid.UUID(user_id),
                connector_type=connector_type,
                status=ConnectorStatus.INACTIVE.value,
                credentials=encrypted_creds,
                connected_at=datetime.utcnow(),
            )

            db.add(connector)
            db.commit()
            db.refresh(connector)

            logger.info(f"Connector created: {connector_type} for user {user_id}")
            return connector, None

        except Exception as e:
            db.rollback()
            logger.error(f"Error creating connector: {e}")
            return None, f"Failed to create connector: {str(e)}"

    @staticmethod
    def get_connector(
        db: Session,
        connector_id: str
    ) -> Optional[Connector]:
        """
        Get connector by ID.

        Args:
            db: Database session
            connector_id: Connector's UUID as string

        Returns:
            Connector object or None
        """
        try:
            conn_uuid = uuid.UUID(connector_id)
            return db.query(Connector).filter(Connector.id == conn_uuid).first()
        except ValueError:
            logger.warning(f"Invalid connector ID format: {connector_id}")
            return None

    @staticmethod
    def get_user_connectors(
        db: Session,
        user_id: str
    ) -> List[Connector]:
        """
        Get all connectors for a user.

        Args:
            db: Database session
            user_id: User's UUID as string

        Returns:
            List of connectors
        """
        try:
            user_uuid = uuid.UUID(user_id)
            return db.query(Connector).filter(Connector.user_id == user_uuid).all()
        except ValueError:
            logger.warning(f"Invalid user ID format: {user_id}")
            return []

    @staticmethod
    def get_user_connector_by_type(
        db: Session,
        user_id: str,
        connector_type: str
    ) -> Optional[Connector]:
        """
        Get specific connector for a user by type.

        Args:
            db: Database session
            user_id: User's UUID as string
            connector_type: Type of connector

        Returns:
            Connector object or None
        """
        try:
            user_uuid = uuid.UUID(user_id)
            return db.query(Connector).filter(
                Connector.user_id == user_uuid,
                Connector.connector_type == connector_type
            ).first()
        except ValueError:
            logger.warning(f"Invalid user ID format: {user_id}")
            return None

    @staticmethod
    def update_connector_status(
        db: Session,
        connector_id: str,
        status: ConnectorStatus
    ) -> Tuple[bool, Optional[str]]:
        """
        Update connector status.

        Args:
            db: Database session
            connector_id: Connector's UUID as string
            status: New status

        Returns:
            Tuple of (success, error_message)
        """
        connector = ConnectorService.get_connector(db, connector_id)

        if not connector:
            return False, "Connector not found"

        try:
            connector.status = status.value
            connector.last_checked = datetime.utcnow()
            db.commit()

            logger.info(f"Connector {connector_id} status updated to {status.value}")
            return True, None

        except Exception as e:
            db.rollback()
            logger.error(f"Error updating connector status: {e}")
            return False, str(e)

    @staticmethod
    def delete_connector(
        db: Session,
        connector_id: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Delete a connector.

        Args:
            db: Database session
            connector_id: Connector's UUID as string

        Returns:
            Tuple of (success, error_message)
        """
        connector = ConnectorService.get_connector(db, connector_id)

        if not connector:
            return False, "Connector not found"

        try:
            db.delete(connector)
            db.commit()

            logger.info(f"Connector deleted: {connector_id}")
            return True, None

        except Exception as e:
            db.rollback()
            logger.error(f"Error deleting connector: {e}")
            return False, str(e)

    @staticmethod
    async def test_connector_connection(
        db: Session,
        connector_id: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Test connector connection.

        Args:
            db: Database session
            connector_id: Connector's UUID as string

        Returns:
            Tuple of (is_valid, error_message)
        """
        connector_record = ConnectorService.get_connector(db, connector_id)

        if not connector_record:
            return False, "Connector not found"

        try:
            # Create connector instance
            connector_instance = ConnectorFactory.create_connector(
                ConnectorType(connector_record.connector_type),
                str(connector_record.user_id),
                connector_record.credentials
            )

            if not connector_instance:
                return False, "Failed to create connector instance"

            # Test connection
            is_valid, error_msg = await connector_instance.test_connection()

            # Update status based on test result
            new_status = ConnectorStatus.ACTIVE if is_valid else ConnectorStatus.AUTH_FAILED
            ConnectorService.update_connector_status(db, connector_id, new_status)

            return is_valid, error_msg

        except Exception as e:
            logger.error(f"Error testing connector: {e}")
            ConnectorService.update_connector_status(
                db, connector_id, ConnectorStatus.AUTH_FAILED
            )
            return False, str(e)

    @staticmethod
    def get_connector_actions(
        db: Session,
        connector_id: str
    ) -> List[ConnectorAction]:
        """
        Get all actions for a connector.

        Args:
            db: Database session
            connector_id: Connector's UUID as string

        Returns:
            List of connector actions
        """
        try:
            conn_uuid = uuid.UUID(connector_id)
            return db.query(ConnectorAction).filter(
                ConnectorAction.connector_id == conn_uuid
            ).all()
        except ValueError:
            logger.warning(f"Invalid connector ID format: {connector_id}")
            return []

    @staticmethod
    def enable_action(
        db: Session,
        connector_id: str,
        action_name: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Enable an action for a connector.

        Args:
            db: Database session
            connector_id: Connector's UUID as string
            action_name: Name of the action

        Returns:
            Tuple of (success, error_message)
        """
        try:
            conn_uuid = uuid.UUID(connector_id)

            # Check if action already exists
            action = db.query(ConnectorAction).filter(
                ConnectorAction.connector_id == conn_uuid,
                ConnectorAction.action_name == action_name
            ).first()

            if action:
                action.enabled = True
                action.updated_at = datetime.utcnow()
            else:
                action = ConnectorAction(
                    id=uuid.uuid4(),
                    connector_id=conn_uuid,
                    action_name=action_name,
                    enabled=True
                )
                db.add(action)

            db.commit()
            logger.info(f"Action '{action_name}' enabled for connector {connector_id}")
            return True, None

        except Exception as e:
            db.rollback()
            logger.error(f"Error enabling action: {e}")
            return False, str(e)

    @staticmethod
    def disable_action(
        db: Session,
        connector_id: str,
        action_name: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Disable an action for a connector.

        Args:
            db: Database session
            connector_id: Connector's UUID as string
            action_name: Name of the action

        Returns:
            Tuple of (success, error_message)
        """
        try:
            conn_uuid = uuid.UUID(connector_id)

            action = db.query(ConnectorAction).filter(
                ConnectorAction.connector_id == conn_uuid,
                ConnectorAction.action_name == action_name
            ).first()

            if not action:
                return False, "Action not found"

            action.enabled = False
            action.updated_at = datetime.utcnow()
            db.commit()

            logger.info(f"Action '{action_name}' disabled for connector {connector_id}")
            return True, None

        except Exception as e:
            db.rollback()
            logger.error(f"Error disabling action: {e}")
            return False, str(e)
