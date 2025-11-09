"""
Gmail connector implementation.
"""

from typing import Dict, Any, Optional, Tuple, List
from loguru import logger
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import base64

from .base import BaseConnector, BaseAction, ConnectorType, ActionParameter
from .registry import register_connector


# ==================== ACTIONS ====================

class SendEmailAction(BaseAction):
    """Send an email via Gmail."""

    @property
    def name(self) -> str:
        return "send_email"

    @property
    def description(self) -> str:
        return "Send an email message"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("to", "string", required=True, description="Recipient email address", example="user@example.com"),
            ActionParameter("subject", "string", required=True, description="Email subject", example="Hello World"),
            ActionParameter("body", "string", required=True, description="Email body content", example="This is a test email"),
            ActionParameter("cc", "string", required=False, description="CC email addresses (comma-separated)", example="user2@example.com"),
            ActionParameter("bcc", "string", required=False, description="BCC email addresses (comma-separated)", example="user3@example.com"),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute send email action."""
        try:
            service = self.connector.get_service()

            # Create message
            message = MIMEMultipart()
            message['to'] = params['to']
            message['subject'] = params['subject']

            if 'cc' in params:
                message['cc'] = params['cc']
            if 'bcc' in params:
                message['bcc'] = params['bcc']

            # Add body
            msg_body = MIMEText(params['body'], 'plain')
            message.attach(msg_body)

            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')

            # Send message
            result = service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()

            logger.info(f"Email sent successfully: {result['id']}")
            return {
                "success": True,
                "message_id": result['id'],
                "thread_id": result.get('threadId'),
            }

        except HttpError as e:
            logger.error(f"Gmail API error: {e}")
            raise Exception(f"Failed to send email: {str(e)}")


class ReadInboxAction(BaseAction):
    """Read inbox messages."""

    @property
    def name(self) -> str:
        return "read_inbox"

    @property
    def description(self) -> str:
        return "Read messages from inbox"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("max_results", "number", required=False, description="Maximum number of messages to return", default=10, example=10),
            ActionParameter("include_spam_trash", "boolean", required=False, description="Include spam and trash", default=False, example=False),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute read inbox action."""
        try:
            service = self.connector.get_service()
            max_results = params.get('max_results', 10)
            include_spam_trash = params.get('include_spam_trash', False)

            # List messages
            results = service.users().messages().list(
                userId='me',
                maxResults=max_results,
                includeSpamTrash=include_spam_trash
            ).execute()

            messages = results.get('messages', [])

            # Get full message details
            detailed_messages = []
            for msg in messages:
                msg_detail = service.users().messages().get(
                    userId='me',
                    id=msg['id'],
                    format='metadata',
                    metadataHeaders=['From', 'To', 'Subject', 'Date']
                ).execute()

                headers = {h['name']: h['value'] for h in msg_detail['payload']['headers']}
                detailed_messages.append({
                    'id': msg_detail['id'],
                    'thread_id': msg_detail['threadId'],
                    'from': headers.get('From'),
                    'to': headers.get('To'),
                    'subject': headers.get('Subject'),
                    'date': headers.get('Date'),
                    'snippet': msg_detail.get('snippet'),
                })

            return {
                "success": True,
                "count": len(detailed_messages),
                "messages": detailed_messages,
            }

        except HttpError as e:
            logger.error(f"Gmail API error: {e}")
            raise Exception(f"Failed to read inbox: {str(e)}")


class SearchEmailsAction(BaseAction):
    """Search emails with query."""

    @property
    def name(self) -> str:
        return "search_emails"

    @property
    def description(self) -> str:
        return "Search emails using Gmail query syntax"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("query", "string", required=True, description="Gmail search query", example="from:user@example.com subject:report"),
            ActionParameter("max_results", "number", required=False, description="Maximum results", default=10, example=10),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute search emails action."""
        try:
            service = self.connector.get_service()
            query = params['query']
            max_results = params.get('max_results', 10)

            # Search messages
            results = service.users().messages().list(
                userId='me',
                q=query,
                maxResults=max_results
            ).execute()

            messages = results.get('messages', [])

            # Get message details
            detailed_messages = []
            for msg in messages:
                msg_detail = service.users().messages().get(
                    userId='me',
                    id=msg['id'],
                    format='metadata',
                    metadataHeaders=['From', 'To', 'Subject', 'Date']
                ).execute()

                headers = {h['name']: h['value'] for h in msg_detail['payload']['headers']}
                detailed_messages.append({
                    'id': msg_detail['id'],
                    'thread_id': msg_detail['threadId'],
                    'from': headers.get('From'),
                    'to': headers.get('To'),
                    'subject': headers.get('Subject'),
                    'date': headers.get('Date'),
                    'snippet': msg_detail.get('snippet'),
                })

            return {
                "success": True,
                "query": query,
                "count": len(detailed_messages),
                "messages": detailed_messages,
            }

        except HttpError as e:
            logger.error(f"Gmail API error: {e}")
            raise Exception(f"Failed to search emails: {str(e)}")


class GetEmailByIdAction(BaseAction):
    """Get email by ID."""

    @property
    def name(self) -> str:
        return "get_email_by_id"

    @property
    def description(self) -> str:
        return "Get full email details by message ID"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("message_id", "string", required=True, description="Gmail message ID", example="18c1234567890abcd"),
            ActionParameter("format", "string", required=False, description="Response format: full, metadata, minimal", default="full", example="full"),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute get email by ID action."""
        try:
            service = self.connector.get_service()
            message_id = params['message_id']
            format_type = params.get('format', 'full')

            # Get message
            message = service.users().messages().get(
                userId='me',
                id=message_id,
                format=format_type
            ).execute()

            # Parse headers
            headers = {}
            if 'payload' in message and 'headers' in message['payload']:
                headers = {h['name']: h['value'] for h in message['payload']['headers']}

            # Get body
            body = ""
            if format_type == 'full' and 'payload' in message:
                if 'body' in message['payload'] and 'data' in message['payload']['body']:
                    body = base64.urlsafe_b64decode(message['payload']['body']['data']).decode('utf-8')
                elif 'parts' in message['payload']:
                    for part in message['payload']['parts']:
                        if part['mimeType'] == 'text/plain' and 'data' in part['body']:
                            body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                            break

            return {
                "success": True,
                "id": message['id'],
                "thread_id": message['threadId'],
                "headers": headers,
                "snippet": message.get('snippet'),
                "body": body,
                "label_ids": message.get('labelIds', []),
            }

        except HttpError as e:
            logger.error(f"Gmail API error: {e}")
            raise Exception(f"Failed to get email: {str(e)}")


class DeleteEmailAction(BaseAction):
    """Delete email permanently."""

    @property
    def name(self) -> str:
        return "delete_email"

    @property
    def description(self) -> str:
        return "Permanently delete an email message"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("message_id", "string", required=True, description="Gmail message ID to delete", example="18c1234567890abcd"),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute delete email action."""
        try:
            service = self.connector.get_service()
            message_id = params['message_id']

            # Delete message
            service.users().messages().delete(
                userId='me',
                id=message_id
            ).execute()

            logger.info(f"Email deleted: {message_id}")
            return {
                "success": True,
                "message_id": message_id,
                "deleted": True,
            }

        except HttpError as e:
            logger.error(f"Gmail API error: {e}")
            raise Exception(f"Failed to delete email: {str(e)}")


class MarkAsReadAction(BaseAction):
    """Mark email as read."""

    @property
    def name(self) -> str:
        return "mark_as_read"

    @property
    def description(self) -> str:
        return "Mark an email message as read"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("message_id", "string", required=True, description="Gmail message ID", example="18c1234567890abcd"),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute mark as read action."""
        try:
            service = self.connector.get_service()
            message_id = params['message_id']

            # Modify message to remove UNREAD label
            service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()

            logger.info(f"Email marked as read: {message_id}")
            return {
                "success": True,
                "message_id": message_id,
                "marked_as_read": True,
            }

        except HttpError as e:
            logger.error(f"Gmail API error: {e}")
            raise Exception(f"Failed to mark as read: {str(e)}")


class MarkAsUnreadAction(BaseAction):
    """Mark email as unread."""

    @property
    def name(self) -> str:
        return "mark_as_unread"

    @property
    def description(self) -> str:
        return "Mark an email message as unread"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("message_id", "string", required=True, description="Gmail message ID", example="18c1234567890abcd"),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute mark as unread action."""
        try:
            service = self.connector.get_service()
            message_id = params['message_id']

            # Modify message to add UNREAD label
            service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'addLabelIds': ['UNREAD']}
            ).execute()

            logger.info(f"Email marked as unread: {message_id}")
            return {
                "success": True,
                "message_id": message_id,
                "marked_as_unread": True,
            }

        except HttpError as e:
            logger.error(f"Gmail API error: {e}")
            raise Exception(f"Failed to mark as unread: {str(e)}")


# ==================== CONNECTOR ====================

@register_connector(ConnectorType.GMAIL)
class GmailConnector(BaseConnector):
    """Gmail connector using OAuth 2.0."""

    def __init__(self, user_id: str, credentials: Dict[str, Any]):
        """Initialize Gmail connector."""
        super().__init__(user_id, credentials)
        self._service = None

    @property
    def connector_type(self) -> ConnectorType:
        return ConnectorType.GMAIL

    @property
    def display_name(self) -> str:
        return "Gmail"

    @property
    def requires_oauth(self) -> bool:
        return True

    def _initialize_actions(self):
        """Initialize all Gmail actions."""
        self._actions = {
            "send_email": SendEmailAction(self),
            "read_inbox": ReadInboxAction(self),
            "search_emails": SearchEmailsAction(self),
            "get_email_by_id": GetEmailByIdAction(self),
            "delete_email": DeleteEmailAction(self),
            "mark_as_read": MarkAsReadAction(self),
            "mark_as_unread": MarkAsUnreadAction(self),
        }

    def get_service(self):
        """Get Gmail API service."""
        if not self._service:
            raise Exception("Gmail service not initialized. Call connect() first.")
        return self._service

    async def connect(self) -> Tuple[bool, Optional[str]]:
        """Connect to Gmail API."""
        try:
            # Create credentials from stored OAuth tokens
            creds = Credentials(
                token=self.credentials.get('access_token'),
                refresh_token=self.credentials.get('refresh_token'),
                token_uri='https://oauth2.googleapis.com/token',
                client_id=self.credentials.get('client_id'),
                client_secret=self.credentials.get('client_secret'),
                scopes=['https://www.googleapis.com/auth/gmail.modify']
            )

            # Build service
            self._service = build('gmail', 'v1', credentials=creds)
            self.is_connected = True

            logger.info(f"Gmail connector connected for user {self.user_id}")
            return True, None

        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Failed to connect Gmail: {e}")
            return False, str(e)

    async def disconnect(self) -> bool:
        """Disconnect from Gmail API."""
        self._service = None
        self.is_connected = False
        logger.info(f"Gmail connector disconnected for user {self.user_id}")
        return True

    async def test_connection(self) -> Tuple[bool, Optional[str]]:
        """Test Gmail connection."""
        try:
            # Try to connect first
            success, error = await self.connect()
            if not success:
                return False, error

            # Try a simple API call
            self._service.users().getProfile(userId='me').execute()

            logger.info("Gmail connection test successful")
            return True, None

        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Gmail connection test failed: {e}")
            return False, str(e)

    async def refresh_credentials(self) -> Tuple[bool, Optional[Dict]]:
        """Refresh OAuth credentials."""
        try:
            creds = Credentials(
                token=self.credentials.get('access_token'),
                refresh_token=self.credentials.get('refresh_token'),
                token_uri='https://oauth2.googleapis.com/token',
                client_id=self.credentials.get('client_id'),
                client_secret=self.credentials.get('client_secret'),
            )

            # Refresh token
            creds.refresh(None)

            # Return new credentials
            new_creds = {
                'access_token': creds.token,
                'refresh_token': creds.refresh_token,
                'client_id': self.credentials.get('client_id'),
                'client_secret': self.credentials.get('client_secret'),
            }

            logger.info(f"Gmail credentials refreshed for user {self.user_id}")
            return True, new_creds

        except Exception as e:
            logger.error(f"Failed to refresh Gmail credentials: {e}")
            return False, None
