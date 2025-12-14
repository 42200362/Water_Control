# app/models.py
from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, UniqueConstraint
from sqlalchemy.types import JSON
from sqlalchemy.orm import relationship

from app.db import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=True)

    gender = Column(String, nullable=True)
    weight_kg = Column(Float, nullable=True)
    height_cm = Column(Float, nullable=True)

    role = Column(String, default="user")

    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    devices = relationship("Device", back_populates="owner", cascade="all, delete-orphan")
    camera_config = relationship("CameraConfig", back_populates="user", uselist=False, cascade="all, delete-orphan")


class Device(Base):
    __tablename__ = "devices"

    device_id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=True)

    owner_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    api_key = Column(String, nullable=False)

    owner = relationship("User", back_populates="devices")
    telemetry = relationship("Telemetry", back_populates="device", cascade="all, delete-orphan")


class Telemetry(Base):
    __tablename__ = "telemetry"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String, ForeignKey("devices.device_id"), index=True, nullable=False)

    ts = Column(DateTime, default=datetime.utcnow, index=True)
    metric_type = Column(String, nullable=False)
    value = Column(Float, nullable=False)
    payload = Column(JSON, nullable=True)

    device = relationship("Device", back_populates="telemetry")


class CameraConfig(Base):
    """
    Lưu cấu hình camera theo user:
    - base_url: https://xxxx.ngrok-free.app  (KHÔNG kèm /stream)
    Dashboard sẽ tự ghép /stream.
    """
    __tablename__ = "camera_config"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True, index=True)

    base_url = Column(String, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="camera_config")

    __table_args__ = (
        UniqueConstraint("user_id", name="uq_camera_config_user_id"),
    )
