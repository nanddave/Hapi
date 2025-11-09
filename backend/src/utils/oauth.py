"""
OAuth 2.0 utilities for Google and Slack.
"""

from typing import Dict, Optional, Tuple
from loguru import logger
from google_auth_oauthlib.flow import Flow
from google.oauth2.credentials import Credentials
from slack_sdk.oauth import AuthorizeUrlGenerator, RedirectUriPageRenderer
from slack_sdk.web import WebClient
import secrets
import json

from src.config.settings import settings


class GoogleOAuthHandler:
    """Handler for Google OAuth 2.0 flow."""

    # Gmail scopes
    GMAIL_SCOPES = ['https://www.googleapis.com/auth/gmail.modify']

    # Sheets scopes
    SHEETS_SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

    # Combined scopes for both
    COMBINED_SCOPES = GMAIL_SCOPES + SHEETS_SCOPES

    @staticmethod
    def create_authorization_url(
        connector_type: str,
        state: Optional[str] = None
    ) -> Tuple[str, str]:
        """
        Create Google OAuth authorization URL.

        Args:
            connector_type: Type of connector (gmail, sheets, or both)
            state: Optional state parameter for CSRF protection

        Returns:
            Tuple of (authorization_url, state)
        """
        # Determine scopes based on connector type
        if connector_type == 'gmail':
            scopes = GoogleOAuthHandler.GMAIL_SCOPES
        elif connector_type == 'sheets':
            scopes = GoogleOAuthHandler.SHEETS_SCOPES
        else:
            scopes = GoogleOAuthHandler.COMBINED_SCOPES

        # Generate state if not provided
        if not state:
            state = secrets.token_urlsafe(32)

        try:
            # Create client config
            client_config = {
                "web": {
                    "client_id": settings.google_client_id,
                    "client_secret": settings.google_client_secret,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": [settings.google_redirect_uri],
                }
            }

            # Create flow
            flow = Flow.from_client_config(
                client_config,
                scopes=scopes,
                redirect_uri=settings.google_redirect_uri
            )

            # Generate authorization URL
            authorization_url, _ = flow.authorization_url(
                access_type='offline',
                include_granted_scopes='true',
                state=state,
                prompt='consent'  # Force consent to get refresh token
            )

            logger.info(f"Created Google OAuth URL for {connector_type}")
            return authorization_url, state

        except Exception as e:
            logger.error(f"Failed to create Google OAuth URL: {e}")
            raise

    @staticmethod
    def exchange_code_for_token(code: str) -> Dict:
        """
        Exchange authorization code for access token.

        Args:
            code: Authorization code from OAuth callback

        Returns:
            Credentials dictionary with access_token, refresh_token, etc.
        """
        try:
            # Create client config
            client_config = {
                "web": {
                    "client_id": settings.google_client_id,
                    "client_secret": settings.google_client_secret,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": [settings.google_redirect_uri],
                }
            }

            # Create flow
            flow = Flow.from_client_config(
                client_config,
                scopes=GoogleOAuthHandler.COMBINED_SCOPES,
                redirect_uri=settings.google_redirect_uri
            )

            # Exchange code for token
            flow.fetch_token(code=code)

            # Get credentials
            creds = flow.credentials

            credentials_dict = {
                'access_token': creds.token,
                'refresh_token': creds.refresh_token,
                'token_uri': creds.token_uri,
                'client_id': creds.client_id,
                'client_secret': creds.client_secret,
                'scopes': creds.scopes,
            }

            logger.info("Successfully exchanged code for Google token")
            return credentials_dict

        except Exception as e:
            logger.error(f"Failed to exchange code for token: {e}")
            raise

    @staticmethod
    def refresh_access_token(refresh_token: str) -> Dict:
        """
        Refresh Google access token.

        Args:
            refresh_token: Refresh token

        Returns:
            New credentials dictionary
        """
        try:
            creds = Credentials(
                token=None,
                refresh_token=refresh_token,
                token_uri='https://oauth2.googleapis.com/token',
                client_id=settings.google_client_id,
                client_secret=settings.google_client_secret,
            )

            # Refresh token
            from google.auth.transport.requests import Request
            creds.refresh(Request())

            credentials_dict = {
                'access_token': creds.token,
                'refresh_token': creds.refresh_token or refresh_token,
                'token_uri': creds.token_uri,
                'client_id': creds.client_id,
                'client_secret': creds.client_secret,
            }

            logger.info("Successfully refreshed Google access token")
            return credentials_dict

        except Exception as e:
            logger.error(f"Failed to refresh Google access token: {e}")
            raise


class SlackOAuthHandler:
    """Handler for Slack OAuth 2.0 flow."""

    # Slack scopes
    SCOPES = [
        'channels:read',
        'channels:write',
        'chat:write',
        'files:write',
        'users:read',
        'groups:read',
        'im:read',
        'im:write',
        'mpim:read',
    ]

    @staticmethod
    def create_authorization_url(state: Optional[str] = None) -> Tuple[str, str]:
        """
        Create Slack OAuth authorization URL.

        Args:
            state: Optional state parameter for CSRF protection

        Returns:
            Tuple of (authorization_url, state)
        """
        # Generate state if not provided
        if not state:
            state = secrets.token_urlsafe(32)

        try:
            # Create authorization URL
            url_generator = AuthorizeUrlGenerator(
                client_id=settings.slack_client_id,
                scopes=SlackOAuthHandler.SCOPES,
                redirect_uri=settings.slack_redirect_uri,
            )

            authorization_url = url_generator.generate(state=state)

            logger.info("Created Slack OAuth URL")
            return authorization_url, state

        except Exception as e:
            logger.error(f"Failed to create Slack OAuth URL: {e}")
            raise

    @staticmethod
    def exchange_code_for_token(code: str) -> Dict:
        """
        Exchange authorization code for access token.

        Args:
            code: Authorization code from OAuth callback

        Returns:
            Credentials dictionary with access_token
        """
        try:
            client = WebClient()

            # Exchange code for token
            response = client.oauth_v2_access(
                client_id=settings.slack_client_id,
                client_secret=settings.slack_client_secret,
                code=code,
                redirect_uri=settings.slack_redirect_uri
            )

            if not response['ok']:
                raise Exception(f"Slack OAuth error: {response.get('error')}")

            credentials_dict = {
                'access_token': response['access_token'],
                'token_type': response.get('token_type'),
                'scope': response.get('scope'),
                'bot_user_id': response.get('bot_user_id'),
                'app_id': response.get('app_id'),
                'team': response.get('team'),
                'authed_user': response.get('authed_user'),
            }

            logger.info("Successfully exchanged code for Slack token")
            return credentials_dict

        except Exception as e:
            logger.error(f"Failed to exchange code for Slack token: {e}")
            raise


def generate_oauth_state() -> str:
    """Generate a secure random state for OAuth."""
    return secrets.token_urlsafe(32)


def store_oauth_state(state: str, user_id: str, connector_type: str, redis_client) -> None:
    """
    Store OAuth state in Redis for verification.

    Args:
        state: OAuth state token
        user_id: User's UUID
        connector_type: Type of connector
        redis_client: Redis client instance
    """
    try:
        key = f"oauth_state:{state}"
        value = json.dumps({
            'user_id': user_id,
            'connector_type': connector_type,
        })

        # Store for 10 minutes
        redis_client.set_with_expiry(key, value, 600)

        logger.info(f"Stored OAuth state for user {user_id}")

    except Exception as e:
        logger.error(f"Failed to store OAuth state: {e}")
        raise


def verify_oauth_state(state: str, redis_client) -> Optional[Dict]:
    """
    Verify OAuth state and retrieve associated data.

    Args:
        state: OAuth state token
        redis_client: Redis client instance

    Returns:
        Dictionary with user_id and connector_type, or None if invalid
    """
    try:
        key = f"oauth_state:{state}"
        value = redis_client.get(key)

        if not value:
            logger.warning(f"OAuth state not found or expired: {state}")
            return None

        # Delete state after verification (one-time use)
        redis_client.delete(key)

        data = json.loads(value)
        logger.info(f"Verified OAuth state for user {data['user_id']}")
        return data

    except Exception as e:
        logger.error(f"Failed to verify OAuth state: {e}")
        return None
