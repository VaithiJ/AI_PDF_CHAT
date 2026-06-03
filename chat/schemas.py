from pydantic import BaseModel
from datetime import datetime

class UserCreate(BaseModel):
    name: str
    email: str
    password: str

class UserOut(BaseModel):
    id: int
    name: str
    email: str

    class Config:
        from_attributes = True

class LoginRequest(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class PdfOut(BaseModel):
    id: int
    filename: str
    original_name: str
    chunk_count: int
    uploaded_at: datetime
    owner_id: int

    class Config:
        from_attributes = True