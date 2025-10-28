"""
Controlador para manejar las peticiones HTTP relacionadas con vehículos.
"""
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.vehicle import VehicleCreate, VehicleUpdate, VehicleResponse, VehicleList
from app.services.vehicle_service import VehicleService


class VehicleController:
    """Controlador para operaciones CRUD de vehículos."""
    
    def __init__(self, db: Session):
        self.service = VehicleService(db)
    
    def create_vehicle(self, vehicle_data: VehicleCreate) -> VehicleResponse:
        """Crea un nuevo vehículo."""
        try:
            vehicle = self.service.create_vehicle(vehicle_data)
            return VehicleResponse.model_validate(vehicle)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al crear vehículo: {str(e)}"
            )
    
    def get_vehicle(self, vehicle_id: int) -> VehicleResponse:
        """Obtiene un vehículo por ID."""
        vehicle = self.service.get_vehicle(vehicle_id)
        if not vehicle:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vehículo no encontrado"
            )
        return VehicleResponse.model_validate(vehicle)
    
    def get_vehicle_by_rider(self, rider_id: int) -> VehicleResponse:
        """Obtiene el vehículo de un rider."""
        vehicle = self.service.get_vehicle_by_rider(rider_id)
        if not vehicle:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vehículo no encontrado para este rider"
            )
        return VehicleResponse.model_validate(vehicle)
    
    def get_all_vehicles(self, skip: int = 0, limit: int = 100) -> VehicleList:
        """Obtiene todos los vehículos con paginación."""
        vehicles = self.service.get_all_vehicles(skip=skip, limit=limit)
        vehicles_response = [VehicleResponse.model_validate(v) for v in vehicles]
        return VehicleList(total=len(vehicles_response), vehicles=vehicles_response)
    
    def update_vehicle(self, vehicle_id: int, vehicle_data: VehicleUpdate) -> VehicleResponse:
        """Actualiza un vehículo."""
        try:
            vehicle = self.service.update_vehicle(vehicle_id, vehicle_data)
            if not vehicle:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Vehículo no encontrado"
                )
            return VehicleResponse.model_validate(vehicle)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al actualizar vehículo: {str(e)}"
            )
    
    def delete_vehicle(self, vehicle_id: int) -> dict:
        """Elimina un vehículo."""
        deleted = self.service.delete_vehicle(vehicle_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vehículo no encontrado"
            )
        return {"message": "Vehículo eliminado exitosamente", "vehicle_id": vehicle_id}
