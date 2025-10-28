"""
Rutas de la API para vehículos.
"""
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.controllers.vehicle_controller import VehicleController
from app.schemas.vehicle import VehicleCreate, VehicleUpdate, VehicleResponse, VehicleList


router = APIRouter(
    prefix="/vehicles",
    tags=["vehicles"],
    responses={404: {"description": "No encontrado"}}
)


@router.post(
    "/",
    response_model=VehicleResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear nuevo vehículo",
    description="Crea un nuevo vehículo en el sistema"
)
def create_vehicle(
    vehicle_data: VehicleCreate,
    db: Session = Depends(get_db)
):
    """Endpoint para crear un nuevo vehículo."""
    controller = VehicleController(db)
    return controller.create_vehicle(vehicle_data)


@router.get(
    "/{vehicle_id}",
    response_model=VehicleResponse,
    summary="Obtener vehículo por ID",
    description="Obtiene la información de un vehículo específico por su ID"
)
def get_vehicle(
    vehicle_id: int,
    db: Session = Depends(get_db)
):
    """Endpoint para obtener un vehículo por ID."""
    controller = VehicleController(db)
    return controller.get_vehicle(vehicle_id)


@router.get(
    "/rider/{rider_id}",
    response_model=VehicleResponse,
    summary="Obtener vehículo de un rider",
    description="Obtiene el vehículo asignado a un rider específico"
)
def get_vehicle_by_rider(
    rider_id: int,
    db: Session = Depends(get_db)
):
    """Endpoint para obtener el vehículo de un rider."""
    controller = VehicleController(db)
    return controller.get_vehicle_by_rider(rider_id)


@router.get(
    "/",
    response_model=VehicleList,
    summary="Listar todos los vehículos",
    description="Obtiene una lista de todos los vehículos con paginación"
)
def get_all_vehicles(
    skip: int = Query(0, ge=0, description="Cantidad de registros a saltar"),
    limit: int = Query(100, ge=1, le=1000, description="Límite de registros a retornar"),
    db: Session = Depends(get_db)
):
    """Endpoint para obtener todos los vehículos."""
    controller = VehicleController(db)
    return controller.get_all_vehicles(skip=skip, limit=limit)


@router.put(
    "/{vehicle_id}",
    response_model=VehicleResponse,
    summary="Actualizar vehículo",
    description="Actualiza la información de un vehículo existente"
)
def update_vehicle(
    vehicle_id: int,
    vehicle_data: VehicleUpdate,
    db: Session = Depends(get_db)
):
    """Endpoint para actualizar un vehículo."""
    controller = VehicleController(db)
    return controller.update_vehicle(vehicle_id, vehicle_data)


@router.delete(
    "/{vehicle_id}",
    status_code=status.HTTP_200_OK,
    summary="Eliminar vehículo",
    description="Elimina un vehículo del sistema"
)
def delete_vehicle(
    vehicle_id: int,
    db: Session = Depends(get_db)
):
    """Endpoint para eliminar un vehículo."""
    controller = VehicleController(db)
    return controller.delete_vehicle(vehicle_id)
