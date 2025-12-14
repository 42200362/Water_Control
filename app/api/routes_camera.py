# app/api/routes_camera.py
import os
from pathlib import Path
from datetime import datetime

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models import Device, User

router = APIRouter(tags=["camera"])


def _uploads_dir() -> Path:
    # Lưu vào frontend/ để static serve được qua /static/...
    # app/ nằm cùng level với frontend/ (theo cấu trúc bạn đang dùng)
    app_dir = Path(__file__).resolve().parents[1]   # .../app/api -> .../app
    root_dir = app_dir.parent                      # .../
    front_dir = root_dir / "frontend"
    up_dir = front_dir / "uploads" / "cam"
    up_dir.mkdir(parents=True, exist_ok=True)
    return up_dir


@router.post("/ingest/camera-snapshot")
async def ingest_camera_snapshot(
    device_id: str = Form(...),
    api_key: str = Form(...),
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """
    ESP32-CAM gọi endpoint này để upload ảnh snapshot lên server.
    Auth bằng device_id + api_key (giống ingest telemetry).
    """
    device = db.query(Device).filter(Device.device_id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="Device không tồn tại")
    if device.api_key != api_key:
        raise HTTPException(status_code=403, detail="Sai api_key")

    # Chỉ cho phép content-type ảnh cơ bản
    ctype = (image.content_type or "").lower()
    if ctype not in ("image/jpeg", "image/jpg", "image/png"):
        raise HTTPException(status_code=400, detail="Chỉ nhận JPEG/PNG")

    ext = ".jpg" if "jpeg" in ctype or "jpg" in ctype else ".png"

    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
    folder = _uploads_dir() / device_id
    folder.mkdir(parents=True, exist_ok=True)

    filename = f"{ts}{ext}"
    path = folder / filename

    data = await image.read()
    if not data or len(data) < 200:
        raise HTTPException(status_code=400, detail="File ảnh không hợp lệ")

    path.write_bytes(data)

    # Trả URL để dashboard load
    url = f"/static/uploads/cam/{device_id}/{filename}"
    return {"ok": True, "url": url, "bytes": len(data)}


@router.get("/me/camera/latest")
def get_latest_camera_snapshot(
    device_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Web (đã login) gọi để lấy ảnh mới nhất của device camera thuộc user.
    """
    device = db.query(Device).filter(Device.device_id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="Device không tồn tại")
    if device.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Không có quyền")

    folder = _uploads_dir() / device_id
    if not folder.exists():
        return {"url": None}

    files = []
    for p in folder.iterdir():
        if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg", ".png"):
            files.append(p)

    if not files:
        return {"url": None}

    latest = max(files, key=lambda x: x.stat().st_mtime)
    url = f"/static/uploads/cam/{device_id}/{latest.name}"
    return {"url": url}
