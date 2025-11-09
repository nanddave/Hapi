"""
User service for handling user-related business logic.
"""

from typing import Optional, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import uuid

from src.models.user import User
from src.utils import (
    hash_password,
    verify_password,
    validate_password_strength,
    generate_api_key,
    create_user_token,
)
from loguru import logger


class UserService:
    """Service class for user operations."""

    @staticmethod
    def create_user(db: Session, email: str, password: str) -> Tuple[Optional[User], Optional[str]]:
        """
        Create a new user account.

        Args:
            db: Database session
            email: User's email address
            password: Plain text password

        Returns:
            Tuple of (User object, error message)
            Returns (user, None) on success
            Returns (None, error_message) on failure
        """
        # Validate password strength
        is_valid, validation_message = validate_password_strength(password)
        if not is_valid:
            return None, validation_message

        # Check if user already exists
        existing_user = db.query(User).filter(User.email == email).first()
        if existing_user:
            return None, "User with this email already exists"

        try:
            # Create new user
            user_id = uuid.uuid4()
            password_hashed = hash_password(password)
            api_key = generate_api_key(str(user_id))

            new_user = User(
                id=user_id,
                email=email,
                password_hash=password_hashed,
                api_key=api_key,
                email_verified=False,
            )

            db.add(new_user)
            db.commit()
            db.refresh(new_user)

            logger.info(f"User created successfully: {email}")
            return new_user, None

        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error creating user: {e}")
            return None, "Failed to create user. Email may already exist."
        except Exception as e:
            db.rollback()
            logger.error(f"Unexpected error creating user: {e}")
            return None, "An unexpected error occurred"

    @staticmethod
    def authenticate_user(db: Session, email: str, password: str) -> Tuple[Optional[User], Optional[str]]:
        """
        Authenticate a user with email and password.

        Args:
            db: Database session
            email: User's email
            password: Plain text password

        Returns:
            Tuple of (User object, error message)
            Returns (user, None) on success
            Returns (None, error_message) on failure
        """
        # Find user by email
        user = db.query(User).filter(User.email == email).first()

        if not user:
            logger.warning(f"Login attempt for non-existent user: {email}")
            return None, "Invalid email or password"

        # Verify password
        if not verify_password(password, user.password_hash):
            logger.warning(f"Invalid password attempt for user: {email}")
            return None, "Invalid email or password"

        # Update last login
        try:
            user.last_login = datetime.utcnow()
            db.commit()
            db.refresh(user)
        except Exception as e:
            logger.error(f"Error updating last login: {e}")
            # Don't fail authentication if we can't update last login

        logger.info(f"User authenticated successfully: {email}")
        return user, None

    @staticmethod
    def get_user_by_id(db: Session, user_id: str) -> Optional[User]:
        """
        Get user by ID.

        Args:
            db: Database session
            user_id: User's UUID as string

        Returns:
            User object or None
        """
        try:
            user_uuid = uuid.UUID(user_id)
            return db.query(User).filter(User.id == user_uuid).first()
        except ValueError:
            logger.warning(f"Invalid user ID format: {user_id}")
            return None

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """
        Get user by email.

        Args:
            db: Database session
            email: User's email

        Returns:
            User object or None
        """
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def get_user_by_api_key(db: Session, api_key: str) -> Optional[User]:
        """
        Get user by API key.

        Args:
            db: Database session
            api_key: User's API key

        Returns:
            User object or None
        """
        return db.query(User).filter(User.api_key == api_key).first()

    @staticmethod
    def regenerate_api_key(db: Session, user_id: str) -> Tuple[Optional[str], Optional[str]]:
        """
        Regenerate API key for a user.

        Args:
            db: Database session
            user_id: User's UUID as string

        Returns:
            Tuple of (new_api_key, error_message)
            Returns (api_key, None) on success
            Returns (None, error_message) on failure
        """
        user = UserService.get_user_by_id(db, user_id)

        if not user:
            return None, "User not found"

        try:
            new_api_key = generate_api_key(user_id)
            user.api_key = new_api_key
            db.commit()
            db.refresh(user)

            logger.info(f"API key regenerated for user: {user.email}")
            return new_api_key, None

        except Exception as e:
            db.rollback()
            logger.error(f"Error regenerating API key: {e}")
            return None, "Failed to regenerate API key"

    @staticmethod
    def verify_email(db: Session, user_id: str) -> Tuple[bool, Optional[str]]:
        """
        Mark user's email as verified.

        Args:
            db: Database session
            user_id: User's UUID as string

        Returns:
            Tuple of (success, error_message)
        """
        user = UserService.get_user_by_id(db, user_id)

        if not user:
            return False, "User not found"

        try:
            user.email_verified = True
            db.commit()
            logger.info(f"Email verified for user: {user.email}")
            return True, None

        except Exception as e:
            db.rollback()
            logger.error(f"Error verifying email: {e}")
            return False, "Failed to verify email"

    @staticmethod
    def create_access_token_for_user(user: User) -> str:
        """
        Create JWT access token for user.

        Args:
            user: User object

        Returns:
            JWT token string
        """
        return create_user_token(str(user.id), user.email)
