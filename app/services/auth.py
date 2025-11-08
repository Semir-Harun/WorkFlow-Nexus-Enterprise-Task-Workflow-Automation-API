from sqlalchemy.orm import Session
from app.models.user import User, RoleEnum
from app.core.security import get_password_hash, verify_password, create_access_token, create_refresh_token


def register_user(db: Session, email: str, password: str, role: RoleEnum = RoleEnum.MEMBER) -> User:
    user = User(email=email, password_hash=get_password_hash(password), role=role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def create_tokens_for_user(user: User):
    payload = {"sub": user.email, "user_id": user.id}
    access = create_access_token(payload)
    refresh = create_refresh_token(payload)
    return {"access_token": access, "refresh_token": refresh}
