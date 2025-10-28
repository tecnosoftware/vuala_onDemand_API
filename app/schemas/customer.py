"""
Schemas de Pydantic para clientes.
"""
from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict, EmailStr, field_validator


# Schemas anidados para relaciones
class RoleNested(BaseModel):
    """Schema para rol anidado."""
    id: int
    name: str
    
    model_config = ConfigDict(from_attributes=True)


class UserNested(BaseModel):
    """Schema para usuario anidado."""
    id: int
    username: str
    email: str
    role: Optional[RoleNested] = None
    
    model_config = ConfigDict(from_attributes=True)


class OrderNested(BaseModel):
    """Schema para orden anidada."""
    id: int
    pickup_address: Optional[str] = Field(None, alias="pickupAddress")
    delivery_address: Optional[str] = Field(None, alias="deliveryAddress")
    status: str
    total_amount: Optional[float] = Field(None, alias="totalAmount")
    created_at: datetime = Field(..., alias="createdAt")
    
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class CustomerBase(BaseModel):
    """Schema base para cliente."""
    name: str = Field(..., max_length=255, description="Nombre")
    lastname: str = Field(..., max_length=255, description="Apellido")
    address: Optional[str] = Field(None, description="Dirección")
    dni: str = Field(..., min_length=5, max_length=50, description="DNI/Identificación")
    dob: Optional[date] = Field(None, description="Fecha de nacimiento")


class CustomerCreate(BaseModel):
    """Schema para crear un cliente con usuario."""
    # Datos del cliente
    name: str = Field(..., max_length=255)
    lastname: str = Field(..., max_length=255)
    dni: str = Field(..., min_length=5, max_length=50)
    address: Optional[str] = None
    dob: Optional[date] = None
    
    # Datos del usuario
    username: str = Field(..., min_length=3, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6)
    role_id: Optional[int] = Field(default=2, alias="roleId")
    
    @field_validator('password')
    @classmethod
    def validate_password_length(cls, v):
        """Valida que la contraseña tenga al menos 6 caracteres."""
        if len(v) < 6:
            raise ValueError("La contraseña debe tener al menos 6 caracteres")
        return v
    
    @field_validator('dni')
    @classmethod
    def validate_dni_length(cls, v):
        """Valida que el DNI tenga al menos 5 caracteres."""
        if len(v) < 5:
            raise ValueError("El DNI debe tener al menos 5 caracteres")
        return v
    
    model_config = ConfigDict(populate_by_name=True)


class CustomerUpdate(BaseModel):
    """Schema para actualizar un cliente."""
    name: Optional[str] = Field(None, max_length=255)
    lastname: Optional[str] = Field(None, max_length=255)
    address: Optional[str] = None
    dob: Optional[date] = None
    
    model_config = ConfigDict(populate_by_name=True)


class CustomerResponse(BaseModel):
    """Schema para respuesta de cliente."""
    id: int
    name: str
    lastname: str
    dni: str
    address: Optional[str] = None
    dob: Optional[date] = None
    user_id: int = Field(..., alias="userId")
    created_at: datetime = Field(..., alias="createdAt")
    updated_at: Optional[datetime] = Field(None, alias="updatedAt")
    user: Optional[UserNested] = None
    
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class CustomerDetailResponse(CustomerResponse):
    """Schema para respuesta detallada de cliente con órdenes."""
    orders: Optional[List[OrderNested]] = []
    
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class CustomerListResponse(BaseModel):
    """Schema para lista de clientes con paginación."""
    customers: List[CustomerResponse]
    total: int
    pages: int
    current_page: int = Field(..., alias="currentPage")
    
    model_config = ConfigDict(populate_by_name=True)


class CustomerStats(BaseModel):
    """Schema para estadísticas de cliente."""
    total_orders: int = Field(..., alias="totalOrders")
    completed_orders: int = Field(..., alias="completedOrders")
    cancelled_orders: int = Field(..., alias="cancelledOrders")
    pending_orders: int = Field(..., alias="pendingOrders")
    total_spent: float = Field(..., alias="totalSpent")
    average_order_value: float = Field(..., alias="averageOrderValue")
    last_order_date: Optional[datetime] = Field(None, alias="lastOrderDate")
    
    model_config = ConfigDict(populate_by_name=True)


class CustomerCreateResponse(BaseModel):
    """Schema para respuesta de creación de cliente."""
    message: str
    customer: CustomerResponse
    user: dict
