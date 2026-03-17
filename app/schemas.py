from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    password: Optional[str] = None
    group: Optional[str] = None  # только для админа

class UserResponse(UserBase):
    id: int
    group: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class ListingBase(BaseModel):
    title: str
    description: Optional[str] = None
    price: float

class ListingCreate(ListingBase):
    pass

class ListingUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None

class ListingResponse(ListingBase):
    id: int
    created_at: datetime
    user_id: int
    author: str
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class LoginData(BaseModel):
    username: str
    password: str

class OKResponse(BaseModel):
    status: str = "ok"

