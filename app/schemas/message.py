
from pydantic import BaseModel, Field


class MessageCreate(BaseModel):
    child_id: int
    receiver_id: int
    message: str = Field(
        ...,
        min_length=5,
        max_length=2000
    )


class MessageResponse(BaseModel):
    id: int
    sender_id: int
    receiver_id: int
    child_id: int | None
    message: str
    is_read: bool
    created_at: str | None = None
