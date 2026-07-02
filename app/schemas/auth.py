from pydantic import BaseModel, EmailStr, Field

class UserRegister(BaseModel):
    email: EmailStr = Field(..., examples=["student@meridian.edu"])
    password: str = Field(...,min_length=8, description="Password must be at least 8 characters", examples=["secure_pass123"])

class OTPVerify(BaseModel):
    email: EmailStr = Field(..., examples=["student@meridian.edu"])
    code: str = Field(..., min_length=6, max_length=6, description="6-Digit numeric Verification Code", examples=["582910"])


class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: str | None = None