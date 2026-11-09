from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    name: str = Field(examples=["Marie"])
    email: EmailStr = Field(examples=["marie@example.com"])
    age: int = Field(ge=18, examples=[25])
    password: str = Field(examples=["motdepasse"])
    bio: str | None = Field(default=None, examples=["J'aime voyager"])

class UserResponse(BaseModel):
    name: str
    email: EmailStr
    age: int
    bio: str | None = None
    role: str


class UserLogin(BaseModel):
    email: EmailStr = Field(examples=["marie@example.com"])
    password: str = Field(examples=["motdepasse"])


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"