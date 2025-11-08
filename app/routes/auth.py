from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from app.schemas.user import UserCreate, UserOut, Token
from app.core.database import get_db
from app.services.auth import register_user, authenticate_user, create_tokens_for_user
from app.models.user import User

from app.core.dependencies import get_current_user
from app.core.config import Settings

settings = Settings()

try:
    # Only import limiter utilities if rate limiting globally enabled
    if settings.ENABLE_RATE_LIMITING:
        from slowapi.util import get_remote_address  # noqa: F401
        from slowapi import Limiter
        from app.main import app  # to reuse existing limiter if set
        limiter = getattr(app.state, 'limiter', None)
    else:
        limiter = None
except Exception:  # pragma: no cover - defensive
    limiter = None

router = APIRouter(prefix="/auth", tags=["auth"])

"""
Auth routes: register, token, and current user.

Note: A previous placeholder for /auth/register returned None and caused
ResponseValidationError in tests. That placeholder route has been removed
so only the real implementation below remains.
"""

if 'limiter' in globals() and limiter:
    register_decorator = limiter.limit("5/minute")
    token_decorator = limiter.limit("10/minute")
else:
    # No-op decorators
    def register_decorator(f):
        return f
    def token_decorator(f):
        return f

@router.post("/register", response_model=UserOut)
@register_decorator
def register(payload: UserCreate, db: Session = Depends(get_db)):
    # uniqueness check
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    user = register_user(db, payload.email, payload.password)
    # metrics counter (optional)
    try:  # pragma: no cover - defensive
        from app.core.metrics import USER_REGISTERED_TOTAL
        USER_REGISTERED_TOTAL.inc()
    except Exception:
        pass
    return user


@router.post("/token", response_model=Token)
@token_decorator
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    tokens = create_tokens_for_user(user)
    return {"access_token": tokens["access_token"], "token_type": "bearer"}


@router.get("/me", response_model=UserOut)
def read_current_user(current_user: User = Depends(get_current_user)):
    return current_user
