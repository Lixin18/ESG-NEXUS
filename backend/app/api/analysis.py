from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.organization import get_db
from app.models import Assessment, ESGDocument

from app.services.esg_analysis_service import (
    extract_document_content,
    analyze_esg_data
)


router = APIRouter(
    prefix="/analysis",
    tags=["ESG Analysis"]
)


@router.get("/assessment/{assessment_id}")
def analyze_assessment(
    assessment_id: UUID,
    db: Session = Depends(get_db)
):

    assessment = db.query(Assessment).filter(
        Assessment.id == assessment_id
    ).first()

    if assessment is None:
        raise HTTPException(
            status_code=404,
            detail="Assessment not found"
        )

    documents = db.query(ESGDocument).filter(
        ESGDocument.assessment_id == assessment_id
    ).all()

    if not documents:
        raise HTTPException(
            status_code=404,
            detail="No documents found for this assessment"
        )

    analysis_results = []

    for document in documents:

        try:
            extracted = extract_document_content(
                document.file_path
            )

            result = analyze_esg_data(extracted)

            analysis_results.append({
                "document_id": str(document.id),
                "filename": document.original_filename,
                "analysis": result
            })

        except Exception as error:
            raise HTTPException(
                status_code=422,
                detail=f"Could not analyze {document.original_filename}: {str(error)}"
            )

    return {
        "assessment_id": str(assessment_id),
        "documents_analyzed": len(analysis_results),
        "results": analysis_results
    }