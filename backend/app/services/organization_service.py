from sqlalchemy import func
from sqlalchemy.orm import Session
from app.models import Organization
from sqlalchemy.exc import IntegrityError

def create_organization(
    db: Session,
    name: str,
    industry: str,
):
    name = name.strip()
    organization = Organization(
        name=name,
        industry=industry
    )
    existing_organization = db.query(Organization).filter(
        func.lower(Organization.name) == name.strip().lower()
    ).first()

    if existing_organization:
        return None
    db.add(organization)

    try:
        db.commit()
        db.refresh(organization)

    except IntegrityError as error:
        db.rollback()

        if getattr(error.orig, "diag", None) and error.orig.diag.constraint_name == "uq_organizations_name_lower":
            return None

        raise

    return organization

def get_organizations(db: Session):
    return db.query(Organization).all()

def get_organization_by_id(db: Session, organization_id):
    return db.query(Organization).filter(
        Organization.id == organization_id
    ).first()

def update_organization(
    db: Session,
    organization_id,
    name: str,
    industry: str | None
):  

    organization = get_organization_by_id(db, organization_id)

    if organization is None:
        return None

    name = name.strip()
    organization.name = name
    organization.industry = industry

    try:
        db.commit()
        db.refresh(organization)

    except Exception:
        db.rollback()
        raise

    return organization

def delete_organization(db: Session, organization_id):
    organization = get_organization_by_id(db, organization_id)

    if organization is None:
        return None

    try:
        db.delete(organization)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return organization