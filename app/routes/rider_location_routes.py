"""
Rutas de la API para ubicaciones de riders.
"""
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.controllers.rider_location_controller import RiderLocationController
from app.schemas.rider_location import (
    RiderLastLocationUpdate,
    RiderLastLocationResponse,
    RiderLocationCreate,
    RiderLocationResponse,
    RiderLocationList
)


router = APIRouter(
    prefix="/rider-locations",
    tags=["rider-locations"],
    responses={404: {"description": "No encontrado"}}
)


@router.put(
    "/last/{rider_id}",
    response_model=RiderLastLocationResponse,
    summary="Actualizar última ubicación",
    description="Actualiza la última ubicación conocida de un rider"
)
def update_last_location(
    rider_id: int,
    location_data: RiderLastLocationUpdate,
    db: Session = Depends(get_db)
):
    """Endpoint para actualizar la última ubicación de un rider."""
    controller = RiderLocationController(db)
    return controller.update_last_location(rider_id, location_data)


@router.get(
    "/last/{rider_id}",
    response_model=RiderLastLocationResponse,
    summary="Obtener última ubicación",
    description="Obtiene la última ubicación conocida de un rider"
)
def get_last_location(
    rider_id: int,
    db: Session = Depends(get_db)
):
    """Endpoint para obtener la última ubicación de un rider."""
    controller = RiderLocationController(db)
    return controller.get_last_location(rider_id)


@router.post(
    "/history",
    response_model=RiderLocationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear registro en historial",
    description="Crea un nuevo registro de ubicación en el historial"
)
def create_location_history(
    location_data: RiderLocationCreate,
    db: Session = Depends(get_db)
):
    """Endpoint para crear un registro en el historial de ubicaciones."""
    controller = RiderLocationController(db)
    return controller.create_location_history(location_data)


@router.get(
    "/history/{rider_id}",
    response_model=RiderLocationList,
    summary="Obtener historial de ubicaciones",
    description="Obtiene el historial de ubicaciones de un rider"
)
def get_location_history(
    rider_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    start_date: Optional[datetime] = Query(None, description="Fecha de inicio"),
    end_date: Optional[datetime] = Query(None, description="Fecha de fin"),
    db: Session = Depends(get_db)
):
    """Endpoint para obtener el historial de ubicaciones de un rider."""
    controller = RiderLocationController(db)
    return controller.get_location_history(rider_id, skip, limit, start_date, end_date)


@router.get(
    "/recent/{rider_id}",
    response_model=RiderLocationList,
    summary="Obtener ubicaciones recientes",
    description="Obtiene las ubicaciones recientes de un rider en los últimos N minutos"
)
def get_recent_locations(
    rider_id: int,
    minutes: int = Query(60, ge=1, le=1440, description="Minutos hacia atrás"),
    db: Session = Depends(get_db)
):
    """Endpoint para obtener ubicaciones recientes de un rider."""
    controller = RiderLocationController(db)
    return controller.get_recent_locations(rider_id, minutes)
