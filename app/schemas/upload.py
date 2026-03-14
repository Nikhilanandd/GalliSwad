import uuid

from pydantic import BaseModel, ConfigDict


class UploadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    file_path: str
    content_type: str
    width: int | None = None
    height: int | None = None
    size_bytes: int
