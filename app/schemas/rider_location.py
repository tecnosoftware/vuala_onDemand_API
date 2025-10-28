"""
Schemas de Pydantic para ubicaciones de riders.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class RiderLastLocationBase(BaseModel):
    """Schema base para última ubicación del rider."""
    rider_id: int = Field(..., description="ID del rider")
    lat: float = Field(..., description="Latitud")
    lng: float = Field(..., description="Longitud")
    speed: Optional[float] = Field(None, description="Velocidad")
    heading: Optional[float] = Field(None, description="Dirección")
    accuracy: Optional[float] = Field(None, description="Precisión")
    battery: Optional[int] = Field(None, ge=0, le=100, description="Nivel de batería")
    source: Optional[str] = Field(None, max_length=20, description="Fuente (ios/android/web)")
    ts: datetime = Field(..., description="Timestamp")


class RiderLastLocationCreate(RiderLastLocationBase):
    """Schema para crear/actualizar última ubicación."""
    pass


class RiderLastLocationUpdate(BaseModel):
    """Schema para actualizar última ubicación."""
    lat: float
    lng: float
    speed: Optional[float] = None
    heading: Optional[float] = None
    accuracy: Optional[float] = None
    battery: Optional[int] = Field(None, ge=0, le=100)
    source: Optional[str] = Field(None, max_length=20)
    ts: datetime


class RiderLastLocationResponse(RiderLastLocationBase):
    """Schema para respuesta de última ubicación."""
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class RiderLocationBase(BaseModel):
    """Schema base para historial de ubicaciones."""
    rider_id: int = Field(..., description="ID del rider")
    lat: float = Field(..., description="Latitud")
    lng: float = Field(..., description="Longitud")
    speed: Optional[float] = Field(None, description="Velocidad")
    heading: Optional[float] = Field(None, description="Dirección")
    accuracy: Optional[float] = Field(None, description="Precisión")
    ts: datetime = Field(..., description="Timestamp")


class RiderLocationCreate(RiderLocationBase):
    """Schema para crear ubicación en historial."""
    pass


class RiderLocationResponse(RiderLocationBase):
    """Schema para respuesta de ubicación."""
    id: int
    
    model_config = ConfigDict(from_attributes=True)


class RiderLocationList(BaseModel):
    """Schema para lista de ubicaciones."""
    total: int
    locations: list[RiderLocationResponse]
