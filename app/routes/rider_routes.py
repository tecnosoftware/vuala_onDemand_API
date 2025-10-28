"""
Rutas de la API para riders.

⚠️ Autenticación Requerida: Todos los endpoints requieren sesión activa.
"""
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.controllers.rider_controller import RiderController
from app.schemas.rider import (
    RiderCreate,
    RiderUpdate,
    RiderListResponse,
    RiderCreateResponse,
    RiderAvailableResponse,
    LocationUpdate,
    LocationUpdateResponse,
    LocationHistoryResponse
)
from app.dependencies.auth import require_auth, require_admin, require_rider
from app.models.user import User


router = APIRouter(
    prefix="/riders",
    tags=["riders"],
    responses={
        401: {"description": "No autorizado"},
        404: {"description": "No encontrado"}
    }
)


# 1. Listar Repartidores
@router.get(
    "/",
    response_model=RiderListResponse,
    status_code=status.HTTP_200_OK,
    summary="Listar Repartidores",
    description="Obtiene todos los repartidores con paginación y filtros."
)
def get_riders(
    page: int = Query(1, ge=1, description="Número de página"),
    limit: int = Query(10, ge=1, le=100, description="Repartidores por página"),
    status: Optional[str] = Query(None, description="Filtrar por estado (IDLE, ON_DELIVERY, OFFLINE)"),
    isActive: Optional[bool] = Query(None, description="Filtrar por activo/inactivo"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    controller = RiderController(db)
    return controller.get_riders(page, limit, status, isActive)


# 2. Crear Repartidor (solo admin)
@router.post(
    "/",
    response_model=RiderCreateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear Repartidor",
    description="Crea un nuevo repartidor asociado a un usuario existente. Solo admin."
)
def create_rider(
    rider_data: RiderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)  # 🔒 Solo admin
):
    controller = RiderController(db)
    return controller.create_rider(rider_data)


# 3. Obtener Repartidor por ID
@router.get(
    "/{id}",
    status_code=status.HTTP_200_OK,
    summary="Obtener Repartidor por ID",
    description="Obtiene los detalles completos de un repartidor específico."
)
def get_rider(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    controller = RiderController(db)
    return controller.get_rider(id)


# 4. Actualizar Repartidor
@router.patch(
    "/{id}",
    status_code=status.HTTP_200_OK,
    summary="Actualizar Repartidor",
    description="Actualiza la información de un repartidor. Soporta múltiples tipos de actualizaciones."
)
def update_rider(
    id: int,
    rider_data: RiderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    controller = RiderController(db)
    return controller.update_rider(id, rider_data)


# 5. Eliminar Repartidor (solo admin)
@router.delete(
    "/{id}",
    status_code=status.HTTP_200_OK,
    summary="Eliminar Repartidor",
    description="Elimina un repartidor del sistema. Solo admin."
)
def delete_rider(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)  # 🔒 Solo admin
):
    controller = RiderController(db)
    return controller.delete_rider(id)


# 6. Obtener Repartidores Disponibles
@router.get(
    "/available",
    response_model=RiderAvailableResponse,
    status_code=status.HTTP_200_OK,
    summary="Obtener Repartidores Disponibles",
    description="Obtiene todos los repartidores que están disponibles para tomar órdenes."
)
def get_available_riders(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    controller = RiderController(db)
    return controller.get_available_riders()


# 7. Actualizar Ubicación de Repartidor (solo rider)
@router.post(
    "/location",
    response_model=LocationUpdateResponse,
    status_code=status.HTTP_200_OK,
    summary="Actualizar Ubicación de Repartidor",
    description="Actualiza la ubicación en tiempo real del repartidor autenticado. Solo riders."
)
def update_location(
    location_data: LocationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_rider)  # 🔒 Solo rider
):
    controller = RiderController(db)
    return controller.update_location_by_user(current_user.id, location_data)


# 8. Obtener Historial de Ubicación
@router.get(
    "/location",
    response_model=LocationHistoryResponse,
    status_code=status.HTTP_200_OK,
    summary="Obtener Historial de Ubicación",
    description="Obtiene el historial de ubicaciones de un repartidor."
)
def get_location_history(
    riderId: int = Query(..., description="ID del repartidor"),
    from_: Optional[datetime] = Query(None, alias="from", description="Fecha desde (ISO 8601)"),
    to: Optional[datetime] = Query(None, description="Fecha hasta (ISO 8601)"),
    limit: int = Query(100, ge=1, le=1000, description="Máximo de registros"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    controller = RiderController(db)
    return controller.get_location_history(riderId, from_, to, limit)
