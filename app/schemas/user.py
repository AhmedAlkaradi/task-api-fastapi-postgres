from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    """Payload for POST /auth/register."""

    email: EmailStr
    password: str


class UserOut(BaseModel):
    """Public representation of a user — no password hash."""

    id: int
    email: EmailStr

    model_config = {"from_attributes": True}


class Token(BaseModel):
    """JWT access token returned by /auth/login."""

    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Claims decoded from a JWT — used internally by auth dependencies."""

    user_id: int | None = None
