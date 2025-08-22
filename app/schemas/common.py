from pydantic import BaseModel

class ErrorResponse(BaseModel):
    status_code: int
    error_message: str
