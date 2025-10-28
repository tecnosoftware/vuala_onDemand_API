"""
Controlador para manejar las peticiones HTTP relacionadas con ubicaciones de riders.
"""
from datetime import datetime
from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.rider_location import (
    RiderLastLocationUpdate,
    RiderLastLocationResponse,
    RiderLocationCreate,
    RiderLocationResponse,
    RiderLocationList
)
from app.services.rider_location_service import RiderLocationService


class RiderLocationController:
    """Controlador para operaciones de ubicaciones de riders."""
    
    def __init__(self, db: Session):
        self.service = RiderLocationService(db)
    
    def update_last_location(self, rider_id: int, location_data: RiderLastLocationUpdate) -> RiderLastLocationResponse:
        """Actualiza la última ubicación de un rider."""
        try:
            location = self.service.update_last_location(location_data, rider_id)
            return RiderLastLocationResponse.model_validate(location)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al actualizar ubicación: {str(e)}"
            )
    
    def get_last_location(self, rider_id: int) -> RiderLastLocationResponse:
        """Obtiene la última ubicación de un rider."""
        location = self.service.get_last_location(rider_id)
        if not location:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ubicación no encontrada"
            )
        return RiderLastLocationResponse.model_validate(location)
    
    def create_location_history(self, location_data: RiderLocationCreate) -> RiderLocationResponse:
        """Crea un registro en el historial de ubicaciones."""
        try:
            location = self.service.create_location_history(location_data)
            return RiderLocationResponse.model_validate(location)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al crear registro de ubicación: {str(e)}"
            )
    
    def get_location_history(
        self,
        rider_id: int,
        skip: int = 0,
        limit: int = 100,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> RiderLocationList:
        """Obtiene el historial de ubicaciones de un rider."""
        locations = self.service.get_location_history(
            rider_id=rider_id,
            skip=skip,
            limit=limit,
            start_date=start_date,
            end_date=end_date
        )
        locations_response = [RiderLocationResponse.model_validate(loc) for loc in locations]
        return RiderLocationList(total=len(locations_response), locations=locations_response)
    
    def get_recent_locations(self, rider_id: int, minutes: int = 60) -> RiderLocationList:
        """Obtiene las ubicaciones recientes de un rider."""
        locations = self.service.get_recent_locations(rider_id, minutes)
        locations_response = [RiderLocationResponse.model_validate(loc) for loc in locations]
        return RiderLocationList(total=len(locations_response), locations=locations_response)
