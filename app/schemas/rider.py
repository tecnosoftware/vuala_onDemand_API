"""
Schemas de Pydantic para riders.
"""
from datetime import datetime
from typing import Optional, List
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict
from app.models.enums import RiderStatus, VehicleType


# Schemas anidados
class UserNestedRider(BaseModel):
    """Schema para usuario anidado en rider."""
    id: int
    name: str
    email: str
    username: Optional[str] = None
    avatar: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


class VehicleNestedRider(BaseModel):
    """Schema para vehículo anidado en rider."""
    id: int
    type: str
    brand: Optional[str] = None
    model: Optional[str] = None
    year: Optional[int] = None
    license_plate: str = Field(..., alias="licensePlate")
    color: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class OrderNestedRider(BaseModel):
    """Schema para orden anidada en rider."""
    id: int
    status: str
    total_amount: Optional[Decimal] = Field(None, alias="totalAmount")
    created_at: datetime = Field(..., alias="createdAt")
    
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class VehicleCreate(BaseModel):
    """Schema para crear vehículo."""
    type: VehicleType
    brand: Optional[str] = None
    model: Optional[str] = None
    year: Optional[int] = None
    license_plate: str = Field(..., alias="licensePlate")
    color: Optional[str] = None
    
    model_config = ConfigDict(populate_by_name=True)


class RiderCreate(BaseModel):
    """Schema para crear un rider."""
    user_id: int = Field(..., alias="userId")
    phone: str
    license_number: Optional[str] = Field(None, alias="licenseNumber")
    vehicle: Optional[VehicleCreate] = None
    
    model_config = ConfigDict(populate_by_name=True)


class RiderUpdate(BaseModel):
    """Schema para actualizar un rider."""
    status: Optional[RiderStatus] = None
    is_active: Optional[bool] = Field(None, alias="isActive")
    rating: Optional[Decimal] = Field(None, ge=0, le=5)
    vehicle: Optional[VehicleCreate] = None
    
    model_config = ConfigDict(populate_by_name=True)


class RiderResponse(BaseModel):
    """Schema para respuesta de rider."""
    id: int
    user_id: int = Field(..., alias="userId")
    phone: str
    license_number: Optional[str] = Field(None, alias="licenseNumber")
    status: str
    is_active: bool = Field(..., alias="isActive")
    rating: Optional[Decimal] = None
    total_deliveries: int = Field(..., alias="totalDeliveries")
    current_lat: Optional[Decimal] = Field(None, alias="currentLat")
    current_lng: Optional[Decimal] = Field(None, alias="currentLng")
    last_location_update: Optional[datetime] = Field(None, alias="lastLocationUpdate")
    user: Optional[UserNestedRider] = None
    vehicle: Optional[VehicleNestedRider] = None
    created_at: datetime = Field(..., alias="createdAt")
    
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class RiderDetailResponse(RiderResponse):
    """Schema para respuesta detallada de rider con órdenes."""
    orders: Optional[List[OrderNestedRider]] = []
    
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class RiderListResponse(BaseModel):
    """Schema para lista de riders con paginación."""
    riders: List[RiderResponse]
    total: int
    pages: int
    current_page: int = Field(..., alias="currentPage")
    
    model_config = ConfigDict(populate_by_name=True)


class RiderCreateResponse(BaseModel):
    """Schema para respuesta de creación de rider."""
    message: str
    rider: RiderResponse


class RiderAvailableResponse(BaseModel):
    """Schema para riders disponibles."""
    riders: List[RiderResponse]
    count: int


class LocationUpdate(BaseModel):
    """Schema para actualizar ubicación."""
    lat: Decimal
    lng: Decimal
    speed: Optional[Decimal] = None
    heading: Optional[Decimal] = Field(None, ge=0, le=360)
    accuracy: Optional[Decimal] = None
    battery: Optional[int] = Field(None, ge=0, le=100)
    source: Optional[str] = None


class LocationUpdateResponse(BaseModel):
    """Schema para respuesta de actualización de ubicación."""
    message: str
    rider: dict


class LocationHistory(BaseModel):
    """Schema para historial de ubicación."""
    id: int
    rider_id: int = Field(..., alias="riderId")
    lat: Decimal
    lng: Decimal
    speed: Optional[Decimal] = None
    heading: Optional[Decimal] = None
    accuracy: Optional[Decimal] = None
    battery: Optional[int] = None
    source: Optional[str] = None
    timestamp: datetime
    
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class LocationHistoryResponse(BaseModel):
    """Schema para respuesta de historial."""
    history: List[LocationHistory]
