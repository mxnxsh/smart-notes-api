from pydantic import BaseModel, ConfigDict, EmailStr, Field

class UserCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=50)
    email: str = EmailStr
    password: str = Field(..., min_length=8)

class UserResponse(BaseModel):
    message: str = "User created successfully"
    id: int
    name: str
    email: str
    model_config = ConfigDict(from_attributes=True)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"