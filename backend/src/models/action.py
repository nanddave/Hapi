"""
Connector Action model for managing enabled actions and their configurations.
"""

from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, func, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid

from src.config.database import Base


class ConnectorAction(Base):
    """
    ConnectorAction model storing enabled actions for each connector.

    Attributes:
        id: Unique action identifier (UUID)
        connector_id: Foreign key to connectors table
        action_name: Name of the action (e.g., 'send_email', 'post_message')
        enabled: Whether the action is enabled
        response_config: Per-action response configuration (optional, for advanced mode)
        created_at: Record creation timestamp
        updated_at: Last update timestamp
    """

    __tablename__ = "connector_actions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    connector_id = Column(UUID(as_uuid=True), ForeignKey("connectors.id", ondelete="CASCADE"), nullable=False, index=True)
    action_name = Column(String(100), nullable=False)
    enabled = Column(Boolean, default=False)
    response_config = Column(JSONB, nullable=True)  # Per-action configuration (advanced mode)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    connector = relationship("Connector", back_populates="actions")

    # Ensure one action per connector
    __table_args__ = (
        UniqueConstraint('connector_id', 'action_name', name='uq_connector_action'),
    )

    def __repr__(self):
        return f"<ConnectorAction(id={self.id}, action={self.action_name}, enabled={self.enabled})>"

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "connector_id": str(self.connector_id),
            "action_name": self.action_name,
            "enabled": self.enabled,
            "response_config": self.response_config,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
