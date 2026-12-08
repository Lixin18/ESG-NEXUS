from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import datetime


class DocumentResponse(BaseModel):

    id: UUID
    assessment_id: UUID
    original_filename: str
    content_type: str | None
    file_size: int
    uploaded_at: datetime

    model_config = ConfigDict(from_attributes=True)