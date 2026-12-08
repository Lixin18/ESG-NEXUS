from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID

from app.api.organization import get_db

from app.schemas.assessment import (
    AssessmentCreate,
    AssessmentResponse,
    AssessmentUpdate
)

from app.services.assessment_service import (
    create_assessment,
    get_assessments,
    get_assessment_by_id,
    update_assessment,
    delete_assessment
)


router = APIRouter(
    prefix="/assessments",
    tags=["Assessments"]
)


@router.get(
    "/",
    response_model=list[AssessmentResponse]
)
def list_assessments(db: Session = Depends(get_db)):
    return get_assessments(db)


@router.post(
    "/",
    response_model=AssessmentResponse,
    status_code=status.HTTP_201_CREATED
)
def register_assessment(
    payload: AssessmentCreate,
    db: Session = Depends(get_db)
):
    assessment = create_assessment(db, payload)

    if assessment is None:
        raise HTTPException(
            status_code=404,
            detail="Organization not found"
        )

    return assessment


@router.get(
    "/{assessment_id}",
    response_model=AssessmentResponse
)
def get_assessment(
    assessment_id: UUID,
    db: Session = Depends(get_db)
):
    assessment = get_assessment_by_id(db, assessment_id)

    if assessment is None:
        raise HTTPException(
            status_code=404,
            detail="Assessment not found"
        )

    return assessment


@router.put(
    "/{assessment_id}",
    response_model=AssessmentResponse
)
def update_assessment_details(
    assessment_id: UUID,
    payload: AssessmentUpdate,
    db: Session = Depends(get_db)
):
    assessment = update_assessment(db, assessment_id, payload)

    if assessment is None:
        raise HTTPException(
            status_code=404,
            detail="Assessment not found"
        )

    return assessment


@router.delete("/{assessment_id}")
def delete_assessment_details(
    assessment_id: UUID,
    db: Session = Depends(get_db)
):
    assessment = delete_assessment(db, assessment_id)

    if assessment is None:
        raise HTTPException(
            status_code=404,
            detail="Assessment not found"
        )

    return {
        "message": "Assessment deleted successfully",
        "assessment_id": str(assessment.id)
    }