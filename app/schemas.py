from datetime import datetime
from typing import Optional, List, Dict, Any

from pydantic import BaseModel, Field
from pydantic.networks import EmailStr


# =====================
# AUTH / USER
# =====================

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)
    full_name: Optional[str] = None
    gender: Optional[str] = None   # "male" | "female"
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: Optional[str] = None
    gender: Optional[str] = None
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None
    role: str = "user"
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(..., min_length=6)


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=6)


# =====================
# DEVICE
# =====================

class DeviceCreate(BaseModel):
    device_id: str = Field(..., min_length=1)
    name: Optional[str] = None


class DeviceCommandIn(BaseModel):
    command: str = Field(..., min_length=1)
    payload: Optional[Dict[str, Any]] = None


class DeviceOut(BaseModel):
    id: int
    device_id: str
    name: Optional[str] = None
    api_key: str
    owner_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# =====================
# TELEMETRY
# =====================

class TelemetryIn(BaseModel):
    device_id: str = Field(..., min_length=1)
    api_key: str = Field(..., min_length=8)
    metric_type: str = Field(..., min_length=1)
    value: float
    payload: Optional[Dict[str, Any]] = None
    
class DeviceTelemetryIn(BaseModel):
    device_id: str = Field(..., min_length=1)
    api_key: str = Field(..., min_length=8)
    metric_type: str = Field(..., min_length=1)
    value: float
    payload: Optional[Dict[str, Any]] = None


class TelemetryOut(BaseModel):
    id: int
    device_id: str
    ts: datetime
    metric_type: str
    value: float
    payload: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True


# =====================
# WATER / DASHBOARD
# =====================

class WaterSummaryOut(BaseModel):
    date: str
    total_ml: float
    percent: float
    plant_state: str
    time_slot: str
    image: str
    target_ml: float


class WaterHistoryDay(BaseModel):
    date: str
    total_ml: float
    percent: float


class WaterHistoryOut(BaseModel):
    days: List[WaterHistoryDay]


class DashboardOut(BaseModel):
    today: WaterSummaryOut
    last_7_days: List[WaterHistoryDay]


# =====================
# CAMERA
# =====================

class CameraBaseUrlIn(BaseModel):
    base_url: str


class CameraBaseUrlOut(BaseModel):
    base_url: Optional[str] = None
