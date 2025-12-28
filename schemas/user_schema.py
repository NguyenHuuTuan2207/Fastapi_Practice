import uuid
from pydantic import BaseModel
from typing import Optional
from .general import ListGeneral,ID_NAME
class UserBase(BaseModel):
    username: str="admin"
    # email: str="admin@gmail.com"
    password:str="123456"

class UserCreate(UserBase):
    pass

class UserResponse(UserBase):
    id: uuid.UUID

class LoginRequest(BaseModel):
    username: str="admin"
    password: str="admin"

class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    # token_type: str = "bearer"

class UserInfoResponse(BaseModel):
    id: str
    username: str
    password: str

class UserUpdate(BaseModel):
    id :uuid.UUID
    username: Optional[str] = None
    password: Optional[str] = None