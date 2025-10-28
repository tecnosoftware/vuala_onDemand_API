"""
Schemas de Pydantic para validación de datos de usuario.
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class RoleNestedUser(BaseModel):
    """Schema para rol anidado en usuario."""
    id: int
    name: str
    
    model_config = ConfigDict(from_attributes=True)


class UserBase(BaseModel):
    """Schema base para usuario."""
    username: str = Field(..., min_length=3, max_length=100, description="Nombre de usuario")
    name: str = Field(..., max_length=255, description="Nombre completo")
    email: EmailStr = Field(..., description="Email del usuario")
    role_id: int = Field(..., description="ID del rol")
    avatar: Optional[str] = Field(None, max_length=500, description="URL del avatar")
    provider_id: Optional[str] = Field(None, max_length=255, description="ID del proveedor de autenticación")
    provider_name: Optional[str] = Field(None, max_length=50, description="Nombre del proveedor")


class UserCreate(BaseModel):
    """Schema para crear un usuario."""
    username: str = Field(..., min_length=3, max_length=100)
    name: str = Field(..., max_length=255)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100, description="Contraseña")
    role_id: int
    avatar: Optional[str] = Field(None, max_length=500)
    provider_id: Optional[str] = Field(None, max_length=255)
    provider_name: Optional[str] = Field(None, max_length=50)


class UserUpdate(BaseModel):
    """Schema para actualizar un usuario."""
    username: Optional[str] = Field(None, min_length=3, max_length=100)
    name: Optional[str] = Field(None, max_length=255)
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(None, min_length=8, max_length=100)
    role_id: Optional[int] = None
    avatar: Optional[str] = Field(None, max_length=500)
    provider_id: Optional[str] = Field(None, max_length=255)
    provider_name: Optional[str] = Field(None, max_length=50)


class UserResponse(BaseModel):
    """Schema para respuesta de usuario (sin datos sensibles)."""
    id: int
    username: str
    name: str
    email: str
    role_id: int = Field(..., alias="roleId")
    avatar: Optional[str] = None
    created_at: datetime = Field(..., alias="createdAt")
    role: Optional[RoleNestedUser] = None
    
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class UserListResponse(BaseModel):
    """Schema para lista de usuarios con paginación."""
    users: List[UserResponse]
    total: int
    pages: int
    current_page: int = Field(..., alias="currentPage")
    
    model_config = ConfigDict(populate_by_name=True)
