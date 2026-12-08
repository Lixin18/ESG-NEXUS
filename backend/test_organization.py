
from app.database import SessionLocal
from app.services.organization_service import (
    create_organization,
    get_organizations
)

db = SessionLocal()

try:
    organization = create_organization(
        db,
        name="ABC Technologies",
        industry="Information Technology"
    )

    print("Organization created:")
    print(organization.id)
    print(organization.name)
    print(organization.industry)

    print("\nAll organizations:")

    organizations = get_organizations(db)

    for org in organizations:
        print(org.name, "-", org.industry)

finally:
    db.close()
