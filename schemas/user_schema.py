from pydantic import BaseModel, EmailStr, Field

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    age: int = Field(ge=18)
    password: str
    bio: str | None = None



class UserResponse(BaseModel):
    name: str
    email: EmailStr
    age: int
    bio: str | None = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str