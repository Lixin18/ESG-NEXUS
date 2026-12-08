from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from uuid import UUID
from fastapi import HTTPException
from app.database import SessionLocal
from app.schemas.organization import (
    OrganizationCreate,
    OrganizationResponse,
    OrganizationUpdate
)

from app.services.organization_service import (
    create_organization,
    get_organizations,
    get_organization_by_id,
    update_organization,
    delete_organization
)

router = APIRouter(
    prefix="/organizations",
    tags=["Organizations"]
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()

@router.get(
    "/",
    response_model=list[OrganizationResponse]
)
def list_organizations(db: Session = Depends(get_db)):
    return get_organizations(db)

@router.post(
    "/",
    response_model=OrganizationResponse,
    status_code=status.HTTP_201_CREATED
)
def register_organization(
    payload: OrganizationCreate,
    db: Session = Depends(get_db)
):
    organization = create_organization(
        db,
        name=payload.name,
        industry=payload.industry
    )

    if organization is None:
        raise HTTPException(
            status_code=409,
            detail="Organization already exists"
        )

    return organization

@router.get(
    "/{organization_id}",
    response_model=OrganizationResponse
)
def get_organization(
    organization_id: UUID,
    db: Session = Depends(get_db)
):
    organization = get_organization_by_id(db, organization_id)

    if organization is None:
        raise HTTPException(
            status_code=404,
            detail="Organization not found"
        )

    return organization

@router.put(
    "/{organization_id}",
    response_model=OrganizationResponse
)
def update_organization_details(
    organization_id: UUID,
    payload: OrganizationUpdate,
    db: Session = Depends(get_db)
):
    organization = update_organization(
        db,
        organization_id,
        payload.name,
        payload.industry
    )

    if organization is None:
        raise HTTPException(
            status_code=404,
            detail="Organization not found"
        )

    return organization

@router.delete("/{organization_id}")
def delete_organization_details(
    organization_id: UUID,
    db: Session = Depends(get_db)
):
    organization = delete_organization(db, organization_id)

    if organization is None:
        raise HTTPException(
            status_code=404,
            detail="Organization not found"
        )

    return {
        "message": "Organization deleted successfully",
        "organization_id": str(organization.id)
    }