from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional
from app.common.schemas.base_view_model import AbstractBaseViewModel
from app.common.schemas.base_model_config import get_base_model_config


class UserCreate(BaseModel):
    email: EmailStr
    password: str

    model_config = get_base_model_config()


class UserLogin(BaseModel):
    email: EmailStr
    password: str

    model_config = get_base_model_config()


class UserResponse(AbstractBaseViewModel):
    email: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

    model_config = get_base_model_config()

