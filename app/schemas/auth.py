from pydantic import BaseModel, EmailStr


class LoginRequest(BaseModel):
    """Schema for login request."""
    username: EmailStr  # OAuth2PasswordRequestForm uses 'username'
    password: str


class Token(BaseModel):
    """Schema for token response."""
    access_token: str
    token_type: str = "bearer"
    refresh_token: str
