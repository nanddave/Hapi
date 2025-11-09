"""
API Log model for tracking API requests and responses.
"""

from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, func, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid

from src.config.database import Base


class APILog(Base):
    """
    APILog model for logging API requests and responses.

    Attributes:
        id: Unique log identifier (UUID)
        user_id: Foreign key to users table
        connector_type: Type of connector used
        action_name: Name of the action executed
        request_params: JSONB field storing request parameters
        response_data: JSONB field storing response data
        status_code: HTTP status code of the response
        execution_time_ms: Execution time in milliseconds
        error_code: Error code if request failed (nullable)
        created_at: Log creation timestamp
    """

    __tablename__ = "api_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    connector_type = Column(String(50), nullable=True)
    action_name = Column(String(100), nullable=True)
    request_params = Column(JSONB, nullable=True)
    response_data = Column(JSONB, nullable=True)
    status_code = Column(Integer, nullable=False)
    execution_time_ms = Column(Integer, nullable=True)
    error_code = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)

    # Relationships
    user = relationship("User", back_populates="api_logs")

    # Composite index for efficient querying
    __table_args__ = (
        Index('idx_user_created', 'user_id', 'created_at'),
    )

    def __repr__(self):
        return f"<APILog(id={self.id}, connector={self.connector_type}, action={self.action_name}, status={self.status_code})>"

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "connector_type": self.connector_type,
            "action_name": self.action_name,
            "request_params": self.request_params,
            "response_data": self.response_data,
            "status_code": self.status_code,
            "execution_time_ms": self.execution_time_ms,
            "error_code": self.error_code,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
