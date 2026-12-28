from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import os
import secrets
import time
from typing import Any
from uuid import UUID

import jwt
from jwt import InvalidTokenError

from app.core.errors import TooManyRequestsError, UnauthorizedError


SCRYPT_N = 16384
SCRYPT_R = 8
SCRYPT_P = 1
SCRYPT_DKLEN = 32
ALLOWED_JWT_ALGORITHMS = ["HS256"]


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        dklen=SCRYPT_DKLEN,
    )
    return f"scrypt${SCRYPT_N}${SCRYPT_R}${SCRYPT_P}${salt.hex()}${derived.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    parts = stored_hash.split("$")
    if len(parts) != 6 or parts[0] != "scrypt":
        return False
    try:
        n_val = int(parts[1])
        r_val = int(parts[2])
        p_val = int(parts[3])
        salt = bytes.fromhex(parts[4])
        expected = bytes.fromhex(parts[5])
    except ValueError:
        return False
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=n_val,
        r=r_val,
        p=p_val,
        dklen=len(expected),
    )
    return hmac.compare_digest(derived, expected)


def generate_refresh_token() -> str:
    return secrets.token_urlsafe(48)


def hash_refresh_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def create_access_token(
    *,
    subject: str,
    tenant_id: UUID,
    role: str,
    email: str,
    secret: str,
    issuer: str,
    audience: str,
    ttl_minutes: int = 15,
) -> str:
    if len(secret) < 32:
        raise ValueError("JWT secret must be at least 32 characters")
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "tenant_id": str(tenant_id),
        "role": role,
        "email": email,
        "iss": issuer,
        "aud": audience,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=ttl_minutes)).timestamp()),
    }
    return jwt.encode(payload, secret, algorithm="HS256")


def decode_access_token(
    token: str,
    *,
    secret: str,
    issuer: str,
    audience: str,
) -> dict[str, Any]:
    if len(secret) < 32:
        raise UnauthorizedError("JWT authentication is not configured")
    try:
        header = jwt.get_unverified_header(token)
    except InvalidTokenError as exc:
        raise UnauthorizedError("Invalid JWT header") from exc

    alg = header.get("alg")
    if alg != "HS256":
        raise UnauthorizedError("Unsupported JWT algorithm")

    try:
        claims = jwt.decode(
            token,
            secret,
            algorithms=ALLOWED_JWT_ALGORITHMS,
            issuer=issuer,
            audience=audience,
            options={"require": ["exp", "iat", "iss", "aud", "sub", "tenant_id", "role"]},
        )
    except InvalidTokenError as exc:
        raise UnauthorizedError("Invalid or expired access token") from exc

    return claims


class InMemoryRateLimiter:
    def __init__(self, max_attempts: int = 5, window_seconds: int = 60) -> None:
        self._max_attempts = max_attempts
        self._window_seconds = window_seconds
        self._buckets: dict[str, deque[float]] = defaultdict(deque)

    def check_and_record(self, key: str) -> None:
        now = time.monotonic()
        cutoff = now - self._window_seconds
        bucket = self._buckets[key]
        while bucket and bucket[0] < cutoff:
            bucket.popleft()
        if len(bucket) >= self._max_attempts:
            raise TooManyRequestsError("Too many authentication attempts. Try again later.")
        bucket.append(now)

    def reset(self) -> None:
        self._buckets.clear()
