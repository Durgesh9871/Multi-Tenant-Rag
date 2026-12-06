from pydantic import BaseModel, EmailStr, Field


class SignUpRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    display_name: str = Field(min_length=2, max_length=120)


class SignInRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)