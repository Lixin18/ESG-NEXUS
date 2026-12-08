
from pydantic import BaseModel, ConfigDict, Field, field_validator
from uuid import UUID
from datetime import datetime


class OrganizationCreate(BaseModel):
    name: str = Field(
        min_length=2,
        max_length=255
    )
    industry: str | None = Field(
        default=None,
        max_length=150
    )

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        value = value.strip()

        if len(value) < 2:
            raise ValueError("Organization name must contain at least 2 characters")

        return value

    @field_validator("industry")
    @classmethod
    def validate_industry(cls, value):
        if value is not None:
            value = value.strip()

            if value == "":
                return None

        return value


class OrganizationResponse(BaseModel):
    id: UUID
    name: str
    industry: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class OrganizationUpdate(BaseModel):
    name: str = Field(
        min_length=2,
        max_length=255
    )
    industry: str | None = Field(
        default=None,
        max_length=150
    )

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        value = value.strip()

        if len(value) < 2:
            raise ValueError("Organization name must contain at least 2 characters")

        return value

    @field_validator("industry")
    @classmethod
    def validate_industry(cls, value):
        if value is not None:
            value = value.strip()

            if value == "":
                return None

        return value
