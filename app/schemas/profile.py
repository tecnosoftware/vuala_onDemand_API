"""
Schemas de Pydantic para perfil de usuario.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict, field_validator


class ProfileResponse(BaseModel):
    """Schema para respuesta de perfil de usuario."""
    id: int
    name: str
    email: str
    username: str
    avatar: Optional[str] = None
    created_at: datetime = Field(..., alias="createdAt")
    updated_at: datetime = Field(..., alias="updatedAt")
    
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class ProfileGetResponse(BaseModel):
    """Schema para respuesta de obtener perfil."""
    user: ProfileResponse


class ProfileUpdateRequest(BaseModel):
    """Schema para actualizar perfil."""
    name: Optional[str] = Field(None, max_length=255, description="Nombre del usuario")
    username: Optional[str] = Field(None, min_length=3, max_length=100, description="Nombre de usuario único")
    avatar: Optional[str] = Field(None, max_length=500, description="URL del avatar")
    
    model_config = ConfigDict(populate_by_name=True)


class ProfileUpdateResponse(BaseModel):
    """Schema para respuesta de actualización de perfil."""
    success: bool
    message: str
    user: ProfileResponse


class ChangePasswordRequest(BaseModel):
    """Schema para cambiar contraseña."""
    current_password: str = Field(..., alias="currentPassword", description="Contraseña actual")
    new_password: str = Field(..., alias="newPassword", min_length=6, description="Nueva contraseña")
    confirm_password: str = Field(..., alias="confirmPassword", description="Confirmación de nueva contraseña")
    
    @field_validator('new_password')
    @classmethod
    def validate_password_length(cls, v):
        """Valida que la contraseña tenga al menos 6 caracteres."""
        if len(v) < 6:
            raise ValueError("La contraseña debe tener al menos 6 caracteres")
        return v
    
    model_config = ConfigDict(populate_by_name=True)


class ChangePasswordResponse(BaseModel):
    """Schema para respuesta de cambio de contraseña."""
    success: bool
    message: str
