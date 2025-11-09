"""
Response transformation service for customizing API responses.
"""

from typing import Dict, Any, Optional, List
from loguru import logger
from sqlalchemy.orm import Session
import uuid

from src.models.response_config import ConnectorResponseConfig


class ResponseTransformationService:
    """Service for transforming API responses based on user configuration."""

    @staticmethod
    def apply_transformation(
        response_data: Dict[str, Any],
        config: Optional[ConnectorResponseConfig]
    ) -> Dict[str, Any]:
        """
        Apply transformation rules to response data.

        Args:
            response_data: Original response data
            config: Transformation configuration

        Returns:
            Transformed response data
        """
        if not config:
            return response_data

        transformed = response_data.copy()

        # Apply field selection
        if config.field_selections:
            transformed = ResponseTransformationService._select_fields(
                transformed,
                config.field_selections
            )

        # Apply field renaming
        if config.field_renames:
            transformed = ResponseTransformationService._rename_fields(
                transformed,
                config.field_renames
            )

        # Apply transformations
        if config.transformations:
            transformed = ResponseTransformationService._apply_transformations(
                transformed,
                config.transformations
            )

        return transformed

    @staticmethod
    def _select_fields(data: Dict[str, Any], fields: List[str]) -> Dict[str, Any]:
        """
        Select only specified fields from data.

        Args:
            data: Original data
            fields: List of field names to include

        Returns:
            Data with only selected fields
        """
        if not fields:
            return data

        selected = {}
        for field in fields:
            # Support nested fields with dot notation
            if '.' in field:
                parts = field.split('.')
                value = data
                try:
                    for part in parts:
                        if isinstance(value, dict):
                            value = value.get(part)
                        else:
                            value = None
                            break
                    if value is not None:
                        selected[field] = value
                except (KeyError, TypeError):
                    continue
            else:
                if field in data:
                    selected[field] = data[field]

        return selected

    @staticmethod
    def _rename_fields(data: Dict[str, Any], renames: Dict[str, str]) -> Dict[str, Any]:
        """
        Rename fields in data.

        Args:
            data: Original data
            renames: Dictionary mapping old names to new names

        Returns:
            Data with renamed fields
        """
        if not renames:
            return data

        renamed = data.copy()

        for old_name, new_name in renames.items():
            if old_name in renamed:
                renamed[new_name] = renamed.pop(old_name)

        return renamed

    @staticmethod
    def _apply_transformations(data: Dict[str, Any], transformations: List[Dict]) -> Dict[str, Any]:
        """
        Apply custom transformations to data.

        Args:
            data: Original data
            transformations: List of transformation rules

        Returns:
            Transformed data
        """
        if not transformations:
            return data

        transformed = data.copy()

        for rule in transformations:
            field = rule.get('field')
            transform_type = rule.get('type')

            if not field or not transform_type:
                continue

            if field not in transformed:
                continue

            value = transformed[field]

            # Apply transformation based on type
            if transform_type == 'uppercase':
                if isinstance(value, str):
                    transformed[field] = value.upper()

            elif transform_type == 'lowercase':
                if isinstance(value, str):
                    transformed[field] = value.lower()

            elif transform_type == 'capitalize':
                if isinstance(value, str):
                    transformed[field] = value.capitalize()

            elif transform_type == 'truncate':
                max_length = rule.get('max_length', 100)
                if isinstance(value, str):
                    transformed[field] = value[:max_length]

            elif transform_type == 'round':
                decimals = rule.get('decimals', 2)
                if isinstance(value, (int, float)):
                    transformed[field] = round(value, decimals)

            elif transform_type == 'abs':
                if isinstance(value, (int, float)):
                    transformed[field] = abs(value)

            elif transform_type == 'default':
                default_value = rule.get('default')
                if value is None or value == '':
                    transformed[field] = default_value

            elif transform_type == 'format_date':
                # Basic date formatting (can be enhanced)
                format_str = rule.get('format', '%Y-%m-%d')
                if isinstance(value, str):
                    try:
                        from datetime import datetime
                        dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
                        transformed[field] = dt.strftime(format_str)
                    except:
                        pass

        return transformed

    @staticmethod
    def get_response_config(
        db: Session,
        user_id: str,
        connector_type: Optional[str] = None,
        action_name: Optional[str] = None
    ) -> Optional[ConnectorResponseConfig]:
        """
        Get response configuration for user.

        Priority: action-level > connector-level

        Args:
            db: Database session
            user_id: User's UUID as string
            connector_type: Optional connector type
            action_name: Optional action name

        Returns:
            Response configuration or None
        """
        try:
            user_uuid = uuid.UUID(user_id)

            # Try to get action-level config first
            if connector_type and action_name:
                action_config = db.query(ConnectorResponseConfig).filter(
                    ConnectorResponseConfig.user_id == user_uuid,
                    ConnectorResponseConfig.connector_type == connector_type,
                    ConnectorResponseConfig.action_name == action_name
                ).first()

                if action_config:
                    logger.info(f"Using action-level config for {connector_type}.{action_name}")
                    return action_config

            # Fall back to connector-level config
            if connector_type:
                connector_config = db.query(ConnectorResponseConfig).filter(
                    ConnectorResponseConfig.user_id == user_uuid,
                    ConnectorResponseConfig.connector_type == connector_type,
                    ConnectorResponseConfig.action_name == None
                ).first()

                if connector_config:
                    logger.info(f"Using connector-level config for {connector_type}")
                    return connector_config

            return None

        except ValueError:
            logger.warning(f"Invalid user ID format: {user_id}")
            return None

    @staticmethod
    def create_or_update_config(
        db: Session,
        user_id: str,
        connector_type: str,
        field_selections: Optional[List[str]] = None,
        field_renames: Optional[Dict[str, str]] = None,
        transformations: Optional[List[Dict]] = None,
        action_name: Optional[str] = None
    ) -> ConnectorResponseConfig:
        """
        Create or update response configuration.

        Args:
            db: Database session
            user_id: User's UUID as string
            connector_type: Connector type
            field_selections: Fields to include
            field_renames: Field name mappings
            transformations: Transformation rules
            action_name: Optional action name for action-level config

        Returns:
            Response configuration
        """
        try:
            user_uuid = uuid.UUID(user_id)

            # Check if config exists
            existing = db.query(ConnectorResponseConfig).filter(
                ConnectorResponseConfig.user_id == user_uuid,
                ConnectorResponseConfig.connector_type == connector_type,
                ConnectorResponseConfig.action_name == action_name
            ).first()

            if existing:
                # Update existing config
                if field_selections is not None:
                    existing.field_selections = field_selections
                if field_renames is not None:
                    existing.field_renames = field_renames
                if transformations is not None:
                    existing.transformations = transformations

                db.commit()
                db.refresh(existing)

                logger.info(f"Updated response config for {connector_type}")
                return existing
            else:
                # Create new config
                config = ConnectorResponseConfig(
                    id=uuid.uuid4(),
                    user_id=user_uuid,
                    connector_type=connector_type,
                    action_name=action_name,
                    field_selections=field_selections,
                    field_renames=field_renames,
                    transformations=transformations
                )

                db.add(config)
                db.commit()
                db.refresh(config)

                logger.info(f"Created response config for {connector_type}")
                return config

        except Exception as e:
            db.rollback()
            logger.error(f"Failed to create/update config: {e}")
            raise

    @staticmethod
    def delete_config(
        db: Session,
        user_id: str,
        connector_type: str,
        action_name: Optional[str] = None
    ) -> bool:
        """
        Delete response configuration.

        Args:
            db: Database session
            user_id: User's UUID as string
            connector_type: Connector type
            action_name: Optional action name

        Returns:
            True if deleted, False otherwise
        """
        try:
            user_uuid = uuid.UUID(user_id)

            config = db.query(ConnectorResponseConfig).filter(
                ConnectorResponseConfig.user_id == user_uuid,
                ConnectorResponseConfig.connector_type == connector_type,
                ConnectorResponseConfig.action_name == action_name
            ).first()

            if config:
                db.delete(config)
                db.commit()
                logger.info(f"Deleted response config for {connector_type}")
                return True

            return False

        except Exception as e:
            db.rollback()
            logger.error(f"Failed to delete config: {e}")
            return False
