"""
Schemas de Pydantic para roles.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class RoleBase(BaseModel):
    """Schema base para rol."""
    name: str = Field(..., min_length=1, max_length=50, description="Nombre del rol")
    description: Optional[str] = Field(None, max_length=255, description="Descripción del rol")


class RoleCreate(RoleBase):
    """Schema para crear un rol."""
    pass


class RoleUpdate(BaseModel):
    """Schema para actualizar un rol."""
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    description: Optional[str] = Field(None, max_length=255)


class RoleResponse(RoleBase):
    """Schema para respuesta de rol."""
    id: int
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class RoleList(BaseModel):
    """Schema para lista de roles."""
    total: int
    roles: list[RoleResponse]
