"""
Rutas de la API para órdenes.

⚠️ Autenticación Requerida: Todos los endpoints requieren sesión activa.
"""
from typing import Optional
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.controllers.order_controller import OrderController
from app.schemas.order import (
    OrderCreate,
    OrderCreateResponse,
    OrderListResponse,
    AssignRiderRequest,
    AssignRiderResponse
)
from app.dependencies.auth import require_auth
from app.models.user import User


router = APIRouter(
    prefix="/orders",
    tags=["orders"],
    responses={
        401: {"description": "No autorizado"},
        404: {"description": "No encontrado"}
    }
)


@router.post(
    "/",
    response_model=OrderCreateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear Orden",
    description="""
    Crea una nueva orden de delivery asociada al cliente autenticado.
    
    **Campos Requeridos:**
    - pickupAddress: Dirección de recogida
    - deliveryAddress: Dirección de entrega
    - distanceKm: Distancia en kilómetros
    - estimatedTime: Tiempo estimado de entrega
    - estimatedPrice: Precio estimado
    
    **Campos Opcionales:**
    - isScheduled: Si la orden es programada (default: false)
    - scheduledDate: Fecha programada (requerido si isScheduled=true)
    - scheduledTime: Hora programada (requerido si isScheduled=true)
    
    **Validaciones:**
    - Usuario debe estar autenticado
    - Usuario debe tener un cliente asociado
    - Direcciones de recogida y entrega son obligatorias
    - Información de ruta (distancia, tiempo, precio) es obligatoria
    - Si es programada, fecha y hora son requeridas
    
    **Proceso:**
    1. Verifica autenticación del usuario
    2. Obtiene el cliente asociado al usuario
    3. Valida los datos de entrada
    4. Crea la orden con estado "pending"
    5. Asigna totalAmount igual a estimatedPrice
    
    **Autenticación:** Requerida
    """,
    responses={
        201: {
            "description": "Orden creada exitosamente",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "order": {
                            "id": 1,
                            "customer": {
                                "name": "Juan",
                                "lastname": "Pérez"
                            },
                            "pickupAddress": "Calle Origen 123",
                            "deliveryAddress": "Calle Destino 456",
                            "status": "pending"
                        }
                    }
                }
            }
        },
        400: {
            "description": "Datos inválidos",
            "content": {
                "application/json": {
                    "example": {"error": "Direcciones de recogida y entrega son requeridas"}
                }
            }
        },
        404: {
            "description": "Usuario o cliente no encontrado"
        }
    }
)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """
    Endpoint para crear una nueva orden.
    """
    controller = OrderController(db)
    return controller.create_order(order_data, current_user.id)


@router.get(
    "/",
    response_model=OrderListResponse,
    status_code=status.HTTP_200_OK,
    summary="Listar Órdenes",
    description="""
    Obtiene las órdenes del usuario autenticado o todas las órdenes (si es admin).
    
    **Query Parameters:**
    - status: Filtrar por estado (pending, assigned, in_transit, completed, cancelled)
    - all: Obtener todas las órdenes (solo admin) (default: false)
    
    **Estados Disponibles:**
    - pending: Pendiente de asignación
    - assigned: Asignada a repartidor
    - in_transit: En tránsito
    - completed: Completada
    - cancelled: Cancelada
    
    **Filtros Automáticos:**
    - Usuario normal: Solo ve sus propias órdenes
    - Con all=true: Ve todas las órdenes del sistema
    - Con status: Filtra por estado específico
    
    **Autenticación:** Requerida
    """
)
def get_orders(
    status: Optional[str] = Query(None, description="Filtrar por estado"),
    all: bool = Query(False, description="Obtener todas las órdenes (solo admin)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """
    Endpoint para listar órdenes.
    """
    controller = OrderController(db)
    return controller.get_orders(
        user_id=current_user.id,
        status=status,
        all_orders=all
    )


@router.patch(
    "/{id}/assign",
    response_model=AssignRiderResponse,
    status_code=status.HTTP_200_OK,
    summary="Asignar Repartidor a Orden",
    description="""
    Asigna manualmente un repartidor a una orden pendiente.
    
    **Campos Requeridos:**
    - riderId: ID del repartidor a asignar
    
    **Validaciones:**
    - Usuario debe estar autenticado
    - La orden debe existir
    - La orden debe estar en estado "pending"
    - El repartidor debe existir
    - El repartidor debe estar activo (isActive=true)
    - El repartidor no debe estar en otra entrega (status != ON_DELIVERY)
    
    **Proceso de Asignación:**
    1. Verifica que la orden exista y esté pendiente
    2. Verifica que el repartidor exista y esté disponible
    3. Utiliza RiderService.assign_order() para:
       - Actualizar el estado del repartidor a "ON_DELIVERY"
       - Asignar el riderId a la orden
       - Cambiar el estado de la orden a "assigned"
    
    **Autenticación:** Requerida
    """,
    responses={
        200: {
            "description": "Orden asignada exitosamente"
        },
        400: {
            "description": "Error de validación",
            "content": {
                "application/json": {
                    "examples": {
                        "invalid_id": {
                            "summary": "ID inválido",
                            "value": {"error": "ID de orden inválido"}
                        },
                        "rider_required": {
                            "summary": "Rider requerido",
                            "value": {"error": "ID de rider requerido"}
                        },
                        "not_pending": {
                            "summary": "Orden no pendiente",
                            "value": {"error": "La orden está en estado: completed. Solo se pueden asignar órdenes pendientes."}
                        },
                        "rider_not_active": {
                            "summary": "Rider no activo",
                            "value": {"error": "El rider no está activo"}
                        },
                        "rider_busy": {
                            "summary": "Rider ocupado",
                            "value": {"error": "El rider ya está en una entrega"}
                        }
                    }
                }
            }
        },
        404: {
            "description": "Orden o rider no encontrado"
        }
    }
)
def assign_rider(
    id: int,
    assign_data: AssignRiderRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """
    Endpoint para asignar un repartidor a una orden.
    """
    controller = OrderController(db)
    return controller.assign_rider(id, assign_data)
