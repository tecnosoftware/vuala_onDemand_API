"""
Schemas de Pydantic para órdenes.
"""
from datetime import datetime
from typing import Optional, List
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict, field_validator


# Schemas anidados para relaciones
class CustomerNested(BaseModel):
    """Schema para cliente anidado en orden."""
    id: Optional[int] = None
    name: str
    lastname: str
    
    model_config = ConfigDict(from_attributes=True)


class UserNestedSimple(BaseModel):
    """Schema simple para usuario anidado."""
    id: int
    name: str
    email: str
    avatar: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


class VehicleNested(BaseModel):
    """Schema para vehículo anidado."""
    id: int
    type: str
    brand: Optional[str] = None
    model: Optional[str] = None
    license_plate: str = Field(..., alias="licensePlate")
    
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class RiderNested(BaseModel):
    """Schema para rider anidado en orden."""
    id: int
    phone: str
    status: str
    user: Optional[UserNestedSimple] = None
    vehicle: Optional[VehicleNested] = None
    
    model_config = ConfigDict(from_attributes=True)


class OrderCreate(BaseModel):
    """Schema para crear una orden."""
    pickup_address: str = Field(..., alias="pickupAddress", description="Dirección de recogida")
    delivery_address: str = Field(..., alias="deliveryAddress", description="Dirección de entrega")
    is_scheduled: bool = Field(default=False, alias="isScheduled", description="¿Está programada?")
    scheduled_date: Optional[datetime] = Field(None, alias="scheduledDate", description="Fecha programada")
    scheduled_time: Optional[str] = Field(None, alias="scheduledTime", max_length=10, description="Hora programada")
    distance_km: Decimal = Field(..., alias="distanceKm", description="Distancia en km")
    estimated_time: str = Field(..., alias="estimatedTime", max_length=50, description="Tiempo estimado")
    estimated_price: Decimal = Field(..., alias="estimatedPrice", description="Precio estimado")
    
    @field_validator('scheduled_date', 'scheduled_time')
    @classmethod
    def validate_scheduled_fields(cls, v, info):
        """Valida que si es programada, tenga fecha y hora."""
        # Esta validación se hará en el servicio
        return v
    
    model_config = ConfigDict(populate_by_name=True)


class OrderResponse(BaseModel):
    """Schema para respuesta de orden."""
    id: int
    customer_id: Optional[int] = Field(None, alias="customerId")
    customer: Optional[CustomerNested] = None
    rider_id: Optional[int] = Field(None, alias="riderId")
    rider: Optional[RiderNested] = None
    pickup_address: str = Field(..., alias="pickupAddress")
    delivery_address: str = Field(..., alias="deliveryAddress")
    is_scheduled: bool = Field(..., alias="isScheduled")
    scheduled_date: Optional[datetime] = Field(None, alias="scheduledDate")
    scheduled_time: Optional[str] = Field(None, alias="scheduledTime")
    distance_km: Decimal = Field(..., alias="distanceKm")
    estimated_time: str = Field(..., alias="estimatedTime")
    estimated_price: Decimal = Field(..., alias="estimatedPrice")
    total_amount: Optional[Decimal] = Field(None, alias="totalAmount")
    status: str
    created_at: datetime = Field(..., alias="createdAt")
    updated_at: Optional[datetime] = Field(None, alias="updatedAt")
    
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class OrderCreateResponse(BaseModel):
    """Schema para respuesta de creación de orden."""
    success: bool
    order: OrderResponse


class OrderListResponse(BaseModel):
    """Schema para lista de órdenes."""
    orders: List[OrderResponse]


class AssignRiderRequest(BaseModel):
    """Schema para asignar rider a orden."""
    rider_id: int = Field(..., alias="riderId", description="ID del repartidor")
    
    model_config = ConfigDict(populate_by_name=True)


class AssignRiderResponse(BaseModel):
    """Schema para respuesta de asignación de rider."""
    success: bool
    message: str
    order: OrderResponse
