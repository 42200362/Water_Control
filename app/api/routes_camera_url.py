# app/api/routes_camera_url.py
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models import User, CameraConfig
from app.schemas import CameraBaseUrlIn, CameraBaseUrlOut

router = APIRouter(prefix="/me/camera", tags=["camera-ngrok"])


@router.get("/base-url", response_model=CameraBaseUrlOut)
def get_camera_base_url(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cfg = db.query(CameraConfig).filter(CameraConfig.user_id == current_user.id).first()
    if not cfg:
        return CameraBaseUrlOut(base_url=None)
    return CameraBaseUrlOut(base_url=cfg.base_url)


@router.post("/base-url", response_model=CameraBaseUrlOut)
def set_camera_base_url(
    payload: CameraBaseUrlIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cfg = db.query(CameraConfig).filter(CameraConfig.user_id == current_user.id).first()
    if not cfg:
        cfg = CameraConfig(user_id=current_user.id, base_url=payload.base_url, updated_at=datetime.utcnow())
        db.add(cfg)
    else:
        cfg.base_url = payload.base_url
        cfg.updated_at = datetime.utcnow()
        db.add(cfg)

    db.commit()
    db.refresh(cfg)
    return CameraBaseUrlOut(base_url=cfg.base_url)
