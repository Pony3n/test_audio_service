import uuid
from pydantic import BaseModel, Field

class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)

class UserOut(BaseModel):
    user_id: uuid.UUID
    token: str
