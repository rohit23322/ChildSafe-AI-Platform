
from pydantic import BaseModel, Field
from datetime import date
from typing import Optional, Literal


class ChildCreate(BaseModel):

    report_type: Literal["Missing", "Found"] = "Missing"

    child_name: str = Field(..., min_length=2, max_length=100)
    age: int = Field(..., ge=0, le=17)
    gender: str
    height_cm: Optional[int] = None

    last_seen_location: str = Field(
        ..., min_length=2, max_length=255
    )

    missing_date: date
    description: Optional[str] = None

    # Reporter details
    contact_phone: Optional[str] = Field(
        default=None, max_length=20
    )

    reporter_relation: Optional[str] = Field(
        default=None, max_length=50
    )


class ChildResponse(BaseModel):

    id: int
    report_type: str

    child_name: str
    age: int
    gender: str
    height_cm: Optional[int] = None

    last_seen_location: str
    missing_date: date
    description: Optional[str] = None

    contact_phone: Optional[str] = None
    reporter_relation: Optional[str] = None

    image_path: Optional[str] = None
    reported_by: int
    status: str

    class Config:
        from_attributes = True
