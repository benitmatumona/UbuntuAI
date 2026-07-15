import os
import tempfile
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.household import Household
from app.models.waste_classification import WasteClassification
from app.schemas.waste import WasteClassificationOut
from app.agents.cv_agent import classify_waste_image
from app.auth.dependencies import get_current_user
from app.auth.ownership import authorize_household_access

router = APIRouter(prefix="/waste", tags=["waste"])

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_UPLOAD_BYTES = 8 * 1024 * 1024  # 8MB


@router.post("/classify", response_model=WasteClassificationOut)
async def classify_waste(
    household_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    household = db.query(Household).filter(Household.id == household_id).first()
    if not household:
        raise HTTPException(status_code=404, detail="Household not found")
    authorize_household_access(db, household, current_user)

    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(status_code=415, detail="Only JPEG, PNG, or WEBP images are accepted")

    contents = await file.read()
    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Image too large (max 8MB)")

    # Save to a temp file — classify_waste_image() (and a real YOLO model)
    # needs a file path, not raw bytes.
    suffix = os.path.splitext(file.filename or "")[1] or ".jpg"
    tmp_path = os.path.join(tempfile.gettempdir(), f"ubuntuai_waste_{uuid.uuid4().hex}{suffix}")
    try:
        with open(tmp_path, "wb") as f:
            f.write(contents)

        result = classify_waste_image(tmp_path, original_filename=file.filename)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

    record = WasteClassification(
        household_id=household_id,
        category=result["category"],
        source=result["source"],
        confidence=result["confidence"],
        image_filename=file.filename,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return record
