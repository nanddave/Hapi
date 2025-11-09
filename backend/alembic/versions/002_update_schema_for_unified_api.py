"""Update schema for unified API - fix APILog and ConnectorResponseConfig

Revision ID: 002_update_schema
Revises: 001_initial_schema
Create Date: 2025-11-08 16:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '002_update_schema'
down_revision: Union[str, None] = '001_initial_schema'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Upgrade schema:
    1. Add request_params and response_data to api_logs table
    2. Recreate connector_response_configs with user_id + connector_type instead of connector_id
    """
    
    # ========== Update api_logs table ==========
    # Add new JSONB columns for request_params and response_data
    op.add_column('api_logs', sa.Column('request_params', postgresql.JSONB(astext_type=sa.Text()), nullable=True))
    op.add_column('api_logs', sa.Column('response_data', postgresql.JSONB(astext_type=sa.Text()), nullable=True))
    
    
    # ========== Recreate connector_response_configs table ==========
    # Drop existing table (data loss acceptable as this is a breaking change)
    op.drop_index('ix_connector_response_configs_connector_id', table_name='connector_response_configs')
    op.drop_table('connector_response_configs')
    
    # Create new table with updated schema
    op.create_table(
        'connector_response_configs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('connector_type', sa.String(50), nullable=False),
        sa.Column('action_name', sa.String(100), nullable=True),
        sa.Column('field_selections', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('field_renames', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('transformations', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
    )
    
    # Create indexes
    op.create_index('ix_connector_response_configs_user_id', 'connector_response_configs', ['user_id'])
    op.create_index('ix_connector_response_configs_connector_type', 'connector_response_configs', ['connector_type'])
    
    # Create composite unique constraint for user_id + connector_type + action_name
    op.create_index(
        'idx_user_connector_action',
        'connector_response_configs',
        ['user_id', 'connector_type', 'action_name'],
        unique=True
    )


def downgrade() -> None:
    """
    Downgrade schema - revert changes
    """
    
    # ========== Revert api_logs table ==========
    op.drop_column('api_logs', 'response_data')
    op.drop_column('api_logs', 'request_params')
    
    
    # ========== Revert connector_response_configs table ==========
    # Drop new table
    op.drop_index('idx_user_connector_action', table_name='connector_response_configs')
    op.drop_index('ix_connector_response_configs_connector_type', table_name='connector_response_configs')
    op.drop_index('ix_connector_response_configs_user_id', table_name='connector_response_configs')
    op.drop_table('connector_response_configs')
    
    # Recreate old table structure
    op.create_table(
        'connector_response_configs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('connector_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('connectors.id', ondelete='CASCADE'), nullable=False),
        sa.Column('config_level', sa.String(20), nullable=False),
        sa.Column('action_name', sa.String(100), nullable=True),
        sa.Column('field_selections', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('field_renames', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('transformations', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
    )
    op.create_index('ix_connector_response_configs_connector_id', 'connector_response_configs', ['connector_id'])

