"""
Connector model for managing third-party service integrations.
"""

from sqlalchemy import Column, String, Text, DateTime, ForeignKey, func, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid

from src.config.database import Base


class Connector(Base):
    """
    Connector model storing user's connected third-party services.

    Attributes:
        id: Unique connector identifier (UUID)
        user_id: Foreign key to users table
        connector_type: Type of connector ('gmail', 'slack', 'sheets', 'postgresql', 'supabase')
        status: Connection status ('active', 'inactive', 'auth_failed')
        credentials: Encrypted credentials/tokens (JSON blob)
        connected_at: First connection timestamp
        last_checked: Last health check timestamp
        created_at: Record creation timestamp
        updated_at: Last update timestamp
    """

    __tablename__ = "connectors"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    connector_type = Column(String(50), nullable=False)
    status = Column(String(20), nullable=False, default="inactive")  # 'active', 'inactive', 'auth_failed'
    credentials = Column(Text, nullable=False)  # Encrypted JSON blob
    connected_at = Column(DateTime(timezone=True), server_default=func.now())
    last_checked = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="connectors")
    actions = relationship("ConnectorAction", back_populates="connector", cascade="all, delete-orphan")

    # Ensure one connector type per user
    __table_args__ = (
        UniqueConstraint('user_id', 'connector_type', name='uq_user_connector_type'),
    )

    def __repr__(self):
        return f"<Connector(id={self.id}, type={self.connector_type}, status={self.status})>"

    def to_dict(self):
        """Convert model to dictionary (excluding credentials)."""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "connector_type": self.connector_type,
            "status": self.status,
            "connected_at": self.connected_at.isoformat() if self.connected_at else None,
            "last_checked": self.last_checked.isoformat() if self.last_checked else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
