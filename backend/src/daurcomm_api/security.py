from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
from pwdlib import PasswordHash

from daurcomm_api.config import get_settings

password_hash = PasswordHash.recommended()
ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, stored_hash: str) -> bool:
    return password_hash.verify(password, stored_hash)


def create_access_token(user_id: UUID, token_version: int) -> str:
    settings = get_settings()
    now = datetime.now(UTC)
    expires_at = now + timedelta(minutes=settings.access_token_minutes)
    payload = {
        "sub": str(user_id),
        "ver": token_version,
        "exp": expires_at,
        "iat": now,
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=ALGORITHM)


def decode_access_token(token: str) -> tuple[UUID, int]:
    settings = get_settings()
    payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[ALGORITHM])
    subject = payload.get("sub")
    token_version = payload.get("ver")
    if not isinstance(subject, str):
        raise jwt.InvalidTokenError("Token subject is missing.")
    if not isinstance(token_version, int) or token_version < 0:
        raise jwt.InvalidTokenError("Token version is missing.")
    return UUID(subject), token_version
