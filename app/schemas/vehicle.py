"""
Schemas de Pydantic para vehículos.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from app.models.enums import VehicleType


class VehicleBase(BaseModel):
    """Schema base para vehículo."""
    rider_id: int = Field(..., description="ID del rider")
    type: VehicleType = Field(..., description="Tipo de vehículo")
    brand: Optional[str] = Field(None, max_length=100, description="Marca")
    model: Optional[str] = Field(None, max_length=100, description="Modelo")
    year: Optional[int] = Field(None, ge=1900, le=2100, description="Año")
    license_plate: str = Field(..., max_length=20, description="Placa")
    color: Optional[str] = Field(None, max_length=50, description="Color")


class VehicleCreate(VehicleBase):
    """Schema para crear un vehículo."""
    pass


class VehicleUpdate(BaseModel):
    """Schema para actualizar un vehículo."""
    type: Optional[VehicleType] = None
    brand: Optional[str] = Field(None, max_length=100)
    model: Optional[str] = Field(None, max_length=100)
    year: Optional[int] = Field(None, ge=1900, le=2100)
    license_plate: Optional[str] = Field(None, max_length=20)
    color: Optional[str] = Field(None, max_length=50)


class VehicleResponse(VehicleBase):
    """Schema para respuesta de vehículo."""
    id: int
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class VehicleList(BaseModel):
    """Schema para lista de vehículos."""
    total: int
    vehicles: list[VehicleResponse]
