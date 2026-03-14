from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    vendor_name: str = Field(min_length=2, max_length=120)
    phone_number: str = Field(min_length=8, max_length=20)
    city: str = Field(min_length=2, max_length=80)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    phone_number: str = Field(min_length=8, max_length=20)
    password: str = Field(min_length=8, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
