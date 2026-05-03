import os
from datetime import UTC, datetime, timedelta
from secrets import compare_digest

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel


ALGORITHM = "HS256"
DEFAULT_TOKEN_EXPIRE_MINUTES = 60

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


def authenticate_user(username: str, password: str) -> bool:
    """Validate OAuth credentials from the local environment."""
    expected_username = _required_env("OAUTH_USERNAME")
    expected_password = _required_env("OAUTH_PASSWORD")

    return compare_digest(username, expected_username) and compare_digest(
        password,
        expected_password,
    )


def create_access_token(subject: str) -> str:
    """Create a signed bearer token for authenticated API requests."""
    now = datetime.now(UTC)
    expires_at = now + timedelta(minutes=_token_expire_minutes())
    payload = {"sub": subject, "iat": now, "exp": expires_at}

    return jwt.encode(payload, _required_env("OAUTH_SECRET_KEY"), algorithm=ALGORITHM)


def require_access_token(token: str = Depends(oauth2_scheme)) -> str:
    """Require a valid bearer token and return its subject."""
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, _required_env("OAUTH_SECRET_KEY"), algorithms=[ALGORITHM])
    except jwt.PyJWTError as exc:
        raise credentials_error from exc

    subject = payload.get("sub")
    if not isinstance(subject, str) or not compare_digest(subject, _required_env("OAUTH_USERNAME")):
        raise credentials_error

    return subject


def _token_expire_minutes() -> int:
    raw_value = os.getenv("OAUTH_TOKEN_EXPIRE_MINUTES")
    if not raw_value:
        return DEFAULT_TOKEN_EXPIRE_MINUTES

    try:
        return int(raw_value)
    except ValueError as exc:
        raise RuntimeError("OAUTH_TOKEN_EXPIRE_MINUTES must be an integer.") from exc


def _required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"{name} must be set.")

    return value
