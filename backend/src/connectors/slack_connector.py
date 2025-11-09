"""
Slack connector implementation.
"""

from typing import Dict, Any, Optional, Tuple, List
from loguru import logger
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

from .base import BaseConnector, BaseAction, ConnectorType, ActionParameter
from .registry import register_connector


# ==================== ACTIONS ====================

class PostMessageAction(BaseAction):
    """Post a message to a Slack channel."""

    @property
    def name(self) -> str:
        return "post_message"

    @property
    def description(self) -> str:
        return "Post a message to a Slack channel"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("channel", "string", required=True, description="Channel ID or name", example="#general"),
            ActionParameter("text", "string", required=True, description="Message text", example="Hello from API!"),
            ActionParameter("thread_ts", "string", required=False, description="Thread timestamp to reply to", example="1234567890.123456"),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute post message action."""
        try:
            client = self.connector.get_client()

            response = client.chat_postMessage(
                channel=params['channel'],
                text=params['text'],
                thread_ts=params.get('thread_ts')
            )

            logger.info(f"Message posted to Slack channel {params['channel']}")
            return {
                "success": True,
                "channel": response['channel'],
                "timestamp": response['ts'],
                "message": response['message'],
            }

        except SlackApiError as e:
            logger.error(f"Slack API error: {e}")
            raise Exception(f"Failed to post message: {e.response['error']}")


class SendDMAction(BaseAction):
    """Send a direct message to a Slack user."""

    @property
    def name(self) -> str:
        return "send_dm"

    @property
    def description(self) -> str:
        return "Send a direct message to a user"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("user_id", "string", required=True, description="User ID to send DM to", example="U01234567"),
            ActionParameter("text", "string", required=True, description="Message text", example="Hello!"),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute send DM action."""
        try:
            client = self.connector.get_client()

            # Open DM conversation
            conversation = client.conversations_open(users=[params['user_id']])
            channel_id = conversation['channel']['id']

            # Send message
            response = client.chat_postMessage(
                channel=channel_id,
                text=params['text']
            )

            logger.info(f"DM sent to user {params['user_id']}")
            return {
                "success": True,
                "channel": channel_id,
                "timestamp": response['ts'],
                "user_id": params['user_id'],
            }

        except SlackApiError as e:
            logger.error(f"Slack API error: {e}")
            raise Exception(f"Failed to send DM: {e.response['error']}")


class ListChannelsAction(BaseAction):
    """List Slack channels."""

    @property
    def name(self) -> str:
        return "list_channels"

    @property
    def description(self) -> str:
        return "List all channels in the workspace"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("limit", "number", required=False, description="Maximum channels to return", default=100, example=50),
            ActionParameter("types", "string", required=False, description="Channel types (public_channel, private_channel, mpim, im)", default="public_channel", example="public_channel"),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute list channels action."""
        try:
            client = self.connector.get_client()

            response = client.conversations_list(
                limit=params.get('limit', 100),
                types=params.get('types', 'public_channel')
            )

            channels = []
            for channel in response['channels']:
                channels.append({
                    'id': channel['id'],
                    'name': channel['name'],
                    'is_private': channel.get('is_private', False),
                    'is_archived': channel.get('is_archived', False),
                    'num_members': channel.get('num_members', 0),
                    'topic': channel.get('topic', {}).get('value', ''),
                    'purpose': channel.get('purpose', {}).get('value', ''),
                })

            logger.info(f"Listed {len(channels)} Slack channels")
            return {
                "success": True,
                "count": len(channels),
                "channels": channels,
            }

        except SlackApiError as e:
            logger.error(f"Slack API error: {e}")
            raise Exception(f"Failed to list channels: {e.response['error']}")


class GetChannelHistoryAction(BaseAction):
    """Get channel message history."""

    @property
    def name(self) -> str:
        return "get_channel_history"

    @property
    def description(self) -> str:
        return "Get message history from a channel"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("channel", "string", required=True, description="Channel ID", example="C01234567"),
            ActionParameter("limit", "number", required=False, description="Number of messages to retrieve", default=10, example=10),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute get channel history action."""
        try:
            client = self.connector.get_client()

            response = client.conversations_history(
                channel=params['channel'],
                limit=params.get('limit', 10)
            )

            messages = []
            for msg in response['messages']:
                messages.append({
                    'timestamp': msg['ts'],
                    'user': msg.get('user'),
                    'text': msg.get('text'),
                    'thread_ts': msg.get('thread_ts'),
                    'reply_count': msg.get('reply_count', 0),
                    'type': msg.get('type'),
                })

            logger.info(f"Retrieved {len(messages)} messages from channel {params['channel']}")
            return {
                "success": True,
                "channel": params['channel'],
                "count": len(messages),
                "messages": messages,
            }

        except SlackApiError as e:
            logger.error(f"Slack API error: {e}")
            raise Exception(f"Failed to get channel history: {e.response['error']}")


class UploadFileAction(BaseAction):
    """Upload a file to Slack."""

    @property
    def name(self) -> str:
        return "upload_file"

    @property
    def description(self) -> str:
        return "Upload a file to a Slack channel"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("channels", "string", required=True, description="Channel IDs (comma-separated)", example="C01234567"),
            ActionParameter("content", "string", required=True, description="File content", example="Hello, this is file content"),
            ActionParameter("filename", "string", required=True, description="File name", example="document.txt"),
            ActionParameter("title", "string", required=False, description="File title", example="My Document"),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute upload file action."""
        try:
            client = self.connector.get_client()

            response = client.files_upload(
                channels=params['channels'],
                content=params['content'],
                filename=params['filename'],
                title=params.get('title')
            )

            file_info = response['file']
            logger.info(f"File uploaded to Slack: {file_info['id']}")
            return {
                "success": True,
                "file_id": file_info['id'],
                "filename": file_info['name'],
                "url": file_info.get('url_private'),
                "size": file_info.get('size'),
            }

        except SlackApiError as e:
            logger.error(f"Slack API error: {e}")
            raise Exception(f"Failed to upload file: {e.response['error']}")


class CreateChannelAction(BaseAction):
    """Create a new Slack channel."""

    @property
    def name(self) -> str:
        return "create_channel"

    @property
    def description(self) -> str:
        return "Create a new Slack channel"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("name", "string", required=True, description="Channel name (lowercase, no spaces)", example="new-project"),
            ActionParameter("is_private", "boolean", required=False, description="Make channel private", default=False, example=False),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute create channel action."""
        try:
            client = self.connector.get_client()

            response = client.conversations_create(
                name=params['name'],
                is_private=params.get('is_private', False)
            )

            channel = response['channel']
            logger.info(f"Slack channel created: {channel['id']}")
            return {
                "success": True,
                "channel_id": channel['id'],
                "channel_name": channel['name'],
                "is_private": channel.get('is_private', False),
            }

        except SlackApiError as e:
            logger.error(f"Slack API error: {e}")
            raise Exception(f"Failed to create channel: {e.response['error']}")


class GetUserInfoAction(BaseAction):
    """Get Slack user information."""

    @property
    def name(self) -> str:
        return "get_user_info"

    @property
    def description(self) -> str:
        return "Get information about a Slack user"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("user_id", "string", required=True, description="User ID", example="U01234567"),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute get user info action."""
        try:
            client = self.connector.get_client()

            response = client.users_info(user=params['user_id'])
            user = response['user']

            logger.info(f"Retrieved info for user {params['user_id']}")
            return {
                "success": True,
                "user_id": user['id'],
                "name": user['name'],
                "real_name": user.get('real_name'),
                "email": user.get('profile', {}).get('email'),
                "is_bot": user.get('is_bot', False),
                "is_admin": user.get('is_admin', False),
                "timezone": user.get('tz'),
            }

        except SlackApiError as e:
            logger.error(f"Slack API error: {e}")
            raise Exception(f"Failed to get user info: {e.response['error']}")


# ==================== CONNECTOR ====================

@register_connector(ConnectorType.SLACK)
class SlackConnector(BaseConnector):
    """Slack connector using OAuth 2.0."""

    def __init__(self, user_id: str, credentials: Dict[str, Any]):
        """Initialize Slack connector."""
        super().__init__(user_id, credentials)
        self._client = None

    @property
    def connector_type(self) -> ConnectorType:
        return ConnectorType.SLACK

    @property
    def display_name(self) -> str:
        return "Slack"

    @property
    def requires_oauth(self) -> bool:
        return True

    def _initialize_actions(self):
        """Initialize all Slack actions."""
        self._actions = {
            "post_message": PostMessageAction(self),
            "send_dm": SendDMAction(self),
            "list_channels": ListChannelsAction(self),
            "get_channel_history": GetChannelHistoryAction(self),
            "upload_file": UploadFileAction(self),
            "create_channel": CreateChannelAction(self),
            "get_user_info": GetUserInfoAction(self),
        }

    def get_client(self) -> WebClient:
        """Get Slack WebClient."""
        if not self._client:
            raise Exception("Slack client not initialized. Call connect() first.")
        return self._client

    async def connect(self) -> Tuple[bool, Optional[str]]:
        """Connect to Slack API."""
        try:
            # Get access token from credentials
            access_token = self.credentials.get('access_token')
            if not access_token:
                return False, "Access token not found in credentials"

            # Create Slack client
            self._client = WebClient(token=access_token)
            self.is_connected = True

            logger.info(f"Slack connector connected for user {self.user_id}")
            return True, None

        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Failed to connect Slack: {e}")
            return False, str(e)

    async def disconnect(self) -> bool:
        """Disconnect from Slack API."""
        self._client = None
        self.is_connected = False
        logger.info(f"Slack connector disconnected for user {self.user_id}")
        return True

    async def test_connection(self) -> Tuple[bool, Optional[str]]:
        """Test Slack connection."""
        try:
            # Try to connect first
            success, error = await self.connect()
            if not success:
                return False, error

            # Test API call
            response = self._client.auth_test()

            if not response['ok']:
                return False, "Authentication failed"

            logger.info("Slack connection test successful")
            return True, None

        except SlackApiError as e:
            self.last_error = str(e)
            logger.error(f"Slack connection test failed: {e}")
            return False, e.response['error']
        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Slack connection test failed: {e}")
            return False, str(e)

    async def refresh_credentials(self) -> Tuple[bool, Optional[Dict]]:
        """Refresh OAuth credentials."""
        # Slack tokens don't expire unless revoked
        # Return current credentials
        logger.info(f"Slack tokens don't require refresh for user {self.user_id}")
        return True, self.credentials
