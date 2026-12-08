from pydantic import BaseModel, ConfigDict, Field
from uuid import UUID
from datetime import datetime


class AssessmentCreate(BaseModel):

    organization_id: UUID

    assessment_name: str = Field(
        min_length=3,
        max_length=255
    )

    reporting_year: int = Field(
        ge=2000,
        le=2100
    )


class AssessmentResponse(BaseModel):

    id: UUID
    organization_id: UUID
    assessment_name: str
    reporting_year: int
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AssessmentUpdate(BaseModel):

    assessment_name: str = Field(
        min_length=3,
        max_length=255
    )

    reporting_year: int = Field(
        ge=2000,
        le=2100
    )

    status: str = Field(
        min_length=1,
        max_length=30
    )