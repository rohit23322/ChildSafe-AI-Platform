
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    func
)

from app.database import Base


class PhotoReview(Base):
    __tablename__ = "photo_reviews"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    missing_child_id = Column(
        Integer,
        ForeignKey("children.id"),
        nullable=False
    )

    found_child_id = Column(
        Integer,
        ForeignKey("children.id"),
        nullable=False
    )

    reviewed_by = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    decision = Column(
        String(50),
        nullable=False
    )

    review_notes = Column(
        Text,
        nullable=False
    )

    created_at = Column(
        DateTime,
        server_default=func.current_timestamp()
    )
