from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    name: str 
    email: EmailStr 
    age: int = Field(ge=18)
    password: str 
    bio: str | None = Field(default=None, examples=["J'aime voyager"])

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    email: EmailStr
    age: int | None = None
    bio: str | None = None
    role: str


class CompleteProfile(BaseModel):
    age: int = Field(ge=18)
    bio: str | None = Field(default=None, max_length=500)


class UserLogin(BaseModel):
    email: EmailStr = Field(examples=["marie@example.com"])
    password: str = Field(examples=["motdepasse"])


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    compte_cree: bool | None = None