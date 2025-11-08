from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional
from app.models.user import RoleEnum
from datetime import datetime


class UserBase(BaseModel):
    email: EmailStr


class UserCreate(UserBase):
    password: str


class UserOut(UserBase):
    id: int
    role: RoleEnum
    created_at: Optional[datetime]
    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
