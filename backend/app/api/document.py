import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.orm import Session

from app.api.organization import get_db
from app.models import Assessment, ESGDocument
from app.schemas.document import DocumentResponse


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".xlsx", ".xls", ".docx", ".doc", ".csv"}
MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post(
    "/upload/{assessment_id}",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED
)
async def upload_document(
    assessment_id: uuid.UUID,
    file: UploadFile = File(...),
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

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required"
        )

    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type"
        )

    stored_filename = f"{uuid.uuid4()}{extension}"
    file_path = UPLOAD_DIR / stored_filename
    file_size = 0

    try:
        with file_path.open("wb") as buffer:

            while True:
                chunk = await file.read(1024 * 1024)

                if not chunk:
                    break

                file_size += len(chunk)

                if file_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="File size exceeds 10 MB limit"
                    )

                buffer.write(chunk)

        document = ESGDocument(
            assessment_id=assessment_id,
            original_filename=file.filename,
            stored_filename=stored_filename,
            file_path=str(file_path),
            content_type=file.content_type,
            file_size=file_size
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        return document

    except Exception:
        db.rollback()
        file_path.unlink(missing_ok=True)
        raise

    finally:
        await file.close()

@router.get(
    "/assessment/{assessment_id}",
    response_model=list[DocumentResponse]
)
def list_assessment_documents(
    assessment_id: uuid.UUID,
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

    return db.query(ESGDocument).filter(
        ESGDocument.assessment_id == assessment_id
    ).all()    