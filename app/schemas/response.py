from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime

class UploadResponse(BaseModel):
    batch_id: str
    status: str
    correlation_id: str
    received_at: datetime

class GenericResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None
