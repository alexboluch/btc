from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


class ProviderOut(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class BlockOut(BaseModel):
    id: int
    currency: str
    block_number: int
    provider: Optional[str] = None
    created_at_provider: Optional[datetime] = None
    saved_at: datetime

    class Config:
        from_attributes = True


class PaginatedBlocks(BaseModel):
    page: int
    size: int
    results: List[BlockOut]