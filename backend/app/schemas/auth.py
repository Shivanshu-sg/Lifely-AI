import uuid

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(
        min_length=4,
        max_length=128,
    )


class LoginRequest(BaseModel):
    email: EmailStr

    password: str


class UserResponse(BaseModel):
    id: uuid.UUID
    email: EmailStr
    is_active: bool

    model_config = {
        "from_attributes": True
    }


class AuthResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse