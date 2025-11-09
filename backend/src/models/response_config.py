"""
Connector Response Configuration model for customizing API responses.
"""

from sqlalchemy import Column, String, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid

from src.config.database import Base


class ConnectorResponseConfig(Base):
    """
    ConnectorResponseConfig model storing response transformation rules.

    This model supports two modes:
    1. Connector-level (Normal Mode): Same config applies to all actions
    2. Action-level (Advanced Mode): Different config per action

    Attributes:
        id: Unique config identifier (UUID)
        user_id: Foreign key to users table
        connector_type: Type of connector (gmail, slack, sheets, etc.)
        action_name: Specific action name (NULL for connector-level config)
        field_selections: JSON array/object defining which fields to include
        field_renames: JSON object mapping original field names to custom names
        transformations: JSON array defining data transformations (date formats, etc.)
        created_at: Record creation timestamp
        updated_at: Last update timestamp
    """

    __tablename__ = "connector_response_configs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    connector_type = Column(String(50), nullable=False, index=True)
    action_name = Column(String(100), nullable=True)  # NULL for connector-level config
    field_selections = Column(JSONB, nullable=True)  # Which fields to include
    field_renames = Column(JSONB, nullable=True)  # Field name mappings
    transformations = Column(JSONB, nullable=True)  # Date formats, etc.
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="response_configs")

    def __repr__(self):
        level = "action" if self.action_name else "connector"
        return f"<ConnectorResponseConfig(id={self.id}, connector={self.connector_type}, level={level}, action={self.action_name})>"

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "connector_type": self.connector_type,
            "action_name": self.action_name,
            "field_selections": self.field_selections,
            "field_renames": self.field_renames,
            "transformations": self.transformations,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
