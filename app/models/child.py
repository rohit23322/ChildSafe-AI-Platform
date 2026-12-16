
from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    DateTime,
    ForeignKey,
    Text,
    func
)

from app.database import Base


class Child(Base):
    __tablename__ = "children"

    # Primary key
    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    # Child information
    child_name = Column(String(100), nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(20), nullable=False)
    height_cm = Column(Integer, nullable=True)

    # Report information
    report_type = Column(
        String(20),
        nullable=False,
        default="Missing",
        server_default="Missing"
    )

    last_seen_location = Column(String(255), nullable=False)
    missing_date = Column(Date, nullable=False)
    description = Column(Text, nullable=True)

    # Child image
    image_path = Column(String(500), nullable=True)

    # Reporter contact information
    contact_phone = Column(String(20), nullable=True)
    reporter_relation = Column(String(50), nullable=True)

    # Report status
    status = Column(
        String(20),
        nullable=False,
        default="Missing",
        server_default="Missing"
    )

    # User who reported the child
    reported_by = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    # Timestamps
    created_at = Column(
        DateTime,
        nullable=False,
        server_default=func.now()
    )

    updated_at = Column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )
