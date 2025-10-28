"""
Rutas de la API para clientes.

⚠️ Autenticación Requerida: Todos los endpoints requieren sesión activa.
"""
from typing import Optional
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.controllers.customer_controller import CustomerController
from app.schemas.customer import (
    CustomerCreate,
    CustomerUpdate,
    CustomerListResponse,
    CustomerCreateResponse
)
from app.dependencies.auth import require_auth
from app.models.user import User


router = APIRouter(
    prefix="/customers",
    tags=["customers"],
    responses={
        401: {"description": "No autorizado"},
        404: {"description": "No encontrado"}
    }
)


@router.get(
    "/",
    response_model=CustomerListResponse,
    status_code=status.HTTP_200_OK,
    summary="Listar Clientes",
    description="""
    Obtiene todos los clientes con paginación y filtros opcionales.
    
    **Query Parameters:**
    - `page`: Número de página (default: 1)
    - `limit`: Clientes por página (default: 10)
    - `userId`: Filtrar por ID de usuario
    - `search`: Búsqueda por nombre, apellido o DNI
    
    **Autenticación:** Requerida
    """
)
def get_customers(
    page: int = Query(1, ge=1, description="Número de página"),
    limit: int = Query(10, ge=1, le=100, description="Clientes por página"),
    userId: Optional[int] = Query(None, description="Filtrar por ID de usuario"),
    search: Optional[str] = Query(None, description="Búsqueda por nombre, apellido o DNI"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """
    Endpoint para listar clientes con paginación y filtros.
    """
    controller = CustomerController(db)
    return controller.get_customers(
        page=page,
        limit=limit,
        user_id=userId,
        search=search
    )


@router.post(
    "/",
    response_model=CustomerCreateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear Cliente",
    description="""
    Crea un nuevo cliente Y su usuario asociado en una transacción atómica.
    
    **Campos Requeridos:**
    - name: Nombre del cliente
    - lastname: Apellido del cliente
    - dni: Documento de identidad (mínimo 5 caracteres)
    - username: Nombre de usuario único
    - email: Email único
    - password: Contraseña (mínimo 6 caracteres)
    
    **Campos Opcionales:**
    - address: Dirección
    - dob: Fecha de nacimiento
    - roleId: ID del rol (default: 2 - customer)
    
    **Validaciones:**
    - DNI no puede estar duplicado
    - Username no puede estar duplicado
    - Email no puede estar duplicado
    - Contraseña mínimo 6 caracteres
    - DNI mínimo 5 caracteres
    
    **Autenticación:** Requerida
    """,
    responses={
        201: {
            "description": "Cliente creado exitosamente",
            "content": {
                "application/json": {
                    "example": {
                        "message": "Cliente y usuario creados exitosamente",
                        "customer": {
                            "id": 2,
                            "name": "María",
                            "lastname": "García",
                            "dni": "87654321",
                            "userId": 6
                        },
                        "user": {
                            "id": 6,
                            "username": "maria123",
                            "email": "maria@ejemplo.com"
                        }
                    }
                }
            }
        },
        400: {
            "description": "Datos inválidos",
            "content": {
                "application/json": {
                    "example": {"error": "Nombre, apellido y DNI son requeridos"}
                }
            }
        },
        409: {
            "description": "Duplicado",
            "content": {
                "application/json": {
                    "example": {"error": "El username o email ya está en uso"}
                }
            }
        }
    }
)
def create_customer(
    customer_data: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """
    Endpoint para crear un nuevo cliente con usuario asociado.
    """
    controller = CustomerController(db)
    return controller.create_customer(customer_data)


@router.get(
    "/{id}",
    status_code=status.HTTP_200_OK,
    summary="Obtener Cliente por ID",
    description="""
    Obtiene los detalles completos de un cliente incluyendo sus órdenes.
    
    **Autenticación:** Requerida
    """,
    responses={
        200: {
            "description": "Cliente encontrado"
        },
        400: {
            "description": "ID inválido",
            "content": {
                "application/json": {
                    "example": {"error": "ID de cliente inválido"}
                }
            }
        },
        404: {
            "description": "Cliente no encontrado",
            "content": {
                "application/json": {
                    "example": {"error": "Cliente no encontrado"}
                }
            }
        }
    }
)
def get_customer(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """
    Endpoint para obtener un cliente por ID con sus órdenes.
    """
    controller = CustomerController(db)
    return controller.get_customer(id)


@router.put(
    "/{id}",
    status_code=status.HTTP_200_OK,
    summary="Actualizar Cliente",
    description="""
    Actualiza la información de un cliente existente.
    
    **Campos Actualizables:**
    - name: Nombre
    - lastname: Apellido
    - address: Dirección
    - dob: Fecha de nacimiento
    
    **Nota:** No se puede actualizar el DNI ni el userId.
    
    **Autenticación:** Requerida
    """,
    responses={
        200: {
            "description": "Cliente actualizado"
        },
        404: {
            "description": "Cliente no encontrado",
            "content": {
                "application/json": {
                    "example": {"error": "Cliente no encontrado"}
                }
            }
        }
    }
)
def update_customer(
    id: int,
    customer_data: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """
    Endpoint para actualizar un cliente.
    """
    controller = CustomerController(db)
    return controller.update_customer(id, customer_data)


@router.delete(
    "/{id}",
    status_code=status.HTTP_200_OK,
    summary="Eliminar Cliente",
    description="""
    Elimina un cliente Y su usuario asociado.
    Solo permite eliminar si no tiene órdenes.
    
    **Validaciones:**
    - El cliente no debe tener órdenes asociadas
    - El cliente debe existir
    
    **Autenticación:** Requerida
    """,
    responses={
        200: {
            "description": "Cliente eliminado",
            "content": {
                "application/json": {
                    "example": {"message": "Cliente y usuario eliminados exitosamente"}
                }
            }
        },
        400: {
            "description": "Cliente tiene órdenes",
            "content": {
                "application/json": {
                    "example": {"error": "No se puede eliminar el cliente porque tiene 3 orden(es) asociada(s)"}
                }
            }
        },
        404: {
            "description": "Cliente no encontrado"
        }
    }
)
def delete_customer(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """
    Endpoint para eliminar un cliente y su usuario.
    """
    controller = CustomerController(db)
    return controller.delete_customer(id)


@router.get(
    "/{id}/stats",
    status_code=status.HTTP_200_OK,
    summary="Obtener Estadísticas de Cliente",
    description="""
    Obtiene estadísticas de un cliente específico.
    
    **Estadísticas incluidas:**
    - Total de órdenes
    - Órdenes completadas
    - Órdenes canceladas
    - Órdenes pendientes
    - Total gastado
    - Promedio por orden
    - Fecha de última orden
    
    **Autenticación:** Requerida
    """,
    responses={
        200: {
            "description": "Estadísticas del cliente"
        },
        404: {
            "description": "Cliente no encontrado",
            "content": {
                "application/json": {
                    "example": {"error": "Cliente no encontrado"}
                }
            }
        }
    }
)
def get_customer_stats(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """
    Endpoint para obtener estadísticas de un cliente.
    """
    controller = CustomerController(db)
    return controller.get_customer_stats(id)
