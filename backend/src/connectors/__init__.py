"""Connectors package."""

from .base import BaseConnector, BaseAction, ConnectorType, ConnectorStatus, ActionParameter
from .registry import ConnectorRegistry, register_connector
from .factory import ConnectorFactory

# Import connectors to register them
from .gmail_connector import GmailConnector
from .slack_connector import SlackConnector
from .sheets_connector import SheetsConnector

__all__ = [
    "BaseConnector",
    "BaseAction",
    "ConnectorType",
    "ConnectorStatus",
    "ActionParameter",
    "ConnectorRegistry",
    "register_connector",
    "ConnectorFactory",
    "GmailConnector",
    "SlackConnector",
    "SheetsConnector",
]
