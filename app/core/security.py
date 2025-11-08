from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import Settings

settings = Settings()

# Dynamically choose hashing scheme based on configuration.
# Default (pbkdf2_sha256) is portable and avoids some bcrypt build issues in constrained test envs.
# For production, set PASSWORD_HASH_SCHEME=bcrypt in the environment (.env or deployment secret).
_scheme = settings.PASSWORD_HASH_SCHEME.lower() if hasattr(settings, "PASSWORD_HASH_SCHEME") else "pbkdf2_sha256"
if _scheme not in {"pbkdf2_sha256", "bcrypt"}:
    # Fallback defensively if an unknown scheme is provided
    _scheme = "pbkdf2_sha256"
pwd_context = CryptContext(schemes=[_scheme], deprecated="auto")

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)