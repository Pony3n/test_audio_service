import uuid
from pydantic import BaseModel

class RecordOut(BaseModel):
    record_id: uuid.UUID
    download_url: str
