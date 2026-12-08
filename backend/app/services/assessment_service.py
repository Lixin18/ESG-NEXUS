from sqlalchemy.orm import Session

from app.models import Assessment


def create_assessment(db: Session, data):

    assessment = Assessment(
        organization_id=data.organization_id,
        assessment_name=data.assessment_name.strip(),
        reporting_year=data.reporting_year
    )

    db.add(assessment)
    db.commit()
    db.refresh(assessment)

    return assessment


def get_assessments(db: Session):

    return db.query(Assessment).all()


def get_assessment_by_id(db: Session, assessment_id):

    return db.query(Assessment).filter(
        Assessment.id == assessment_id
    ).first()


def update_assessment(db: Session, assessment_id, data):

    assessment = get_assessment_by_id(db, assessment_id)

    if assessment is None:
        return None

    assessment.assessment_name = data.assessment_name.strip()
    assessment.reporting_year = data.reporting_year
    assessment.status = data.status

    db.commit()
    db.refresh(assessment)

    return assessment


def delete_assessment(db: Session, assessment_id):

    assessment = get_assessment_by_id(db, assessment_id)

    if assessment is None:
        return None

    db.delete(assessment)
    db.commit()

    return assessment