import uuid

from sqlalchemy import Column, String, DateTime, CheckConstraint, Index, func
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base


class Organization(Base):

    __tablename__ = "organizations"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    name = Column(
        String(255),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "LENGTH(TRIM(name)) >= 2",
            name="check_organization_name_length"
        ),
        Index(
            "uq_organizations_name_lower",
            func.lower(name),
            unique=True
        ),
    )

    industry = Column(
        String(150),
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )