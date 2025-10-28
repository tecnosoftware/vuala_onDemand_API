"""
Schemas de Pydantic para autenticación.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    """Schema para solicitud de registro."""
    name: str = Field(..., min_length=1, description="Nombre completo del usuario")
    email: EmailStr = Field(..., description="Email del usuario")
    password: str = Field(..., min_length=6, description="Contraseña (mínimo 6 caracteres)")
    
    @field_validator('password')
    @classmethod
    def validate_password_length(cls, v):
        """Valida que la contraseña tenga al menos 6 caracteres."""
        if len(v) < 6:
            raise ValueError("La contraseña debe tener al menos 6 caracteres.")
        return v


class LoginRequest(BaseModel):
    """Schema para solicitud de login."""
    email: EmailStr = Field(..., description="Email del usuario")
    password: str = Field(..., description="Contraseña")


class UserResponse(BaseModel):
    """Schema para respuesta de usuario en auth."""
    id: int
    username: str
    name: str
    email: str
    role_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class CustomerResponse(BaseModel):
    """Schema para respuesta de cliente en registro."""
    id: int
    name: str
    lastname: str
    dni: str
    
    class Config:
        from_attributes = True


class RegisterResponse(BaseModel):
    """Schema para respuesta de registro exitoso."""
    message: str
    user: UserResponse
    customer: CustomerResponse


class TokenData(BaseModel):
    """Schema para datos del token."""
    user_id: int
    email: str
    role_id: int
    username: str


class LoginResponse(BaseModel):
    """Schema para respuesta de login exitoso."""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
    expires_in: int = 3600  # 1 hora en segundos


class ErrorResponse(BaseModel):
    """Schema para respuestas de error."""
    message: str
