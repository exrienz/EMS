from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import logging

from app.config import settings
from app.database import async_session_maker
from app.models.user import User

logger = logging.getLogger(__name__)

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against a hashed password."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password for storage."""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """Create a JWT refresh token."""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    """Get the current authenticated user from JWT token with isolated session."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    db = None
    try:
        # Decode JWT token
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id_str: str = payload.get("sub")
        token_type: str = payload.get("type")
        logger.debug(f"Decoded JWT token: user_id={user_id_str}, token_type={token_type}")

        if user_id_str is None or token_type != "access":
            logger.warning(f"Invalid token: user_id={user_id_str}, token_type={token_type}")
            raise credentials_exception

        # Convert user_id from string to integer for database query
        try:
            user_id = int(user_id_str)
        except (ValueError, TypeError) as e:
            logger.error(f"Invalid user ID in token: {user_id_str} - {e}")
            raise credentials_exception
            
        logger.debug(f"Converted user_id to integer: {user_id}")

        # Create an isolated session to avoid dependency injection issues
        logger.debug("Creating database session")
        db = async_session_maker()
        
        # Get user from database
        logger.debug(f"Querying database for user with ID {user_id}")
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        logger.debug(f"Database query result: {user}")

        if user is None:
            logger.warning(f"No user found with ID {user_id}")
            await db.close()
            raise credentials_exception

        logger.debug(f"Found user: {user.email}, is_active={user.is_active}, is_approved={user.is_approved}")

        if not user.is_active:
            logger.warning(f"User {user.email} account is inactive")
            await db.close()
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )

        if not user.is_approved:
            logger.warning(f"User {user.email} account is not approved")
            await db.close()
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is not approved. Please wait for admin approval."
            )

        # Close the session before returning
        logger.debug("Closing database session")
        await db.close()
        logger.debug(f"Successfully authenticated user {user.email}")
        return user

    except HTTPException:
        # Re-raise HTTP exceptions as-is
        logger.debug("HTTPException caught, closing database session if open")
        if db:
            await db.close()
        raise
    except JWTError as e:
        logger.error(f"JWTError during token validation: {e}")
        if db:
            await db.close()
        raise credentials_exception
    except Exception as e:
        # Log the exception for debugging
        logger.error(f"Unexpected error during user authentication: {e}", exc_info=True)
        if db:
            await db.close()
        raise credentials_exception


async def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    """Require the current user to be an admin."""
    if not current_user.is_admin():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    return current_user


async def get_current_engineer(current_user: User = Depends(get_current_user)) -> User:
    """Require the current user to be an engineer or admin."""
    if not current_user.is_engineer():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Engineer privileges required"
        )
    return current_user


async def get_current_auditor(current_user: User = Depends(get_current_user)) -> User:
    """Require the current user to be an auditor or admin."""
    if not current_user.is_auditor():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Auditor privileges required"
        )
    return current_user


async def authenticate_user(db: AsyncSession, email: str, password: str) -> Optional[User]:
    """Authenticate a user by email and password."""
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None

    return user
