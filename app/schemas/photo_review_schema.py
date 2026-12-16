
from pydantic import BaseModel, Field
from typing import Literal


class PhotoReviewCreate(BaseModel):

    missing_child_id: int = Field(..., gt=0)

    found_child_id: int = Field(..., gt=0)

    decision: Literal[
        "Possible Match",
        "Not a Match",
        "Needs Further Review"
    ]

    review_notes: str = Field(
        ...,
        min_length=3,
        max_length=2000
    )


class PhotoReviewResponse(BaseModel):

    id: int

    missing_child_id: int

    found_child_id: int

    reviewed_by: int

    decision: str

    review_notes: str

    created_at: object

    class Config:
        from_attributes = True
