from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services import municipality_service
from app.schemas.municipality import MunicipalityKPIOut, ZoneFeatureCollection
from app.auth.dependencies import require_role

router = APIRouter(prefix="/municipalities", tags=["municipalities"])


@router.get("/{municipality_id}/kpis", response_model=MunicipalityKPIOut)
def read_municipality_kpis(
    municipality_id: int,
    db: Session = Depends(get_db),
    _user: dict = Depends(require_role("municipality")),
):
    result = municipality_service.get_municipality_kpis(db, municipality_id)
    if not result:
        raise HTTPException(status_code=404, detail="Municipality not found")
    return result


@router.get("/{municipality_id}/zones", response_model=ZoneFeatureCollection)
def read_municipality_zones(
    municipality_id: int,
    db: Session = Depends(get_db),
    _user: dict = Depends(require_role("municipality")),
):
    result = municipality_service.get_municipality_zones_geojson(db, municipality_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Municipality not found")
    return result
