"""
Schemas de Pydantic para socios de entrega.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class DeliveryPartnerBase(BaseModel):
    """Schema base para socio de entrega."""
    name: str = Field(..., max_length=255, description="Nombre")
    email: EmailStr = Field(..., description="Email")
    phone: Optional[str] = Field(None, max_length=20, description="Teléfono")
    status: str = Field(default="active", max_length=50, description="Estado")


class DeliveryPartnerCreate(DeliveryPartnerBase):
    """Schema para crear un socio de entrega."""
    pass


class DeliveryPartnerUpdate(BaseModel):
    """Schema para actualizar un socio de entrega."""
    name: Optional[str] = Field(None, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    status: Optional[str] = Field(None, max_length=50)


class DeliveryPartnerResponse(DeliveryPartnerBase):
    """Schema para respuesta de socio de entrega."""
    id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class DeliveryPartnerList(BaseModel):
    """Schema para lista de socios de entrega."""
    total: int
    partners: list[DeliveryPartnerResponse]
