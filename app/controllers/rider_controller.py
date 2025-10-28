"""
Controlador para manejar las peticiones HTTP relacionadas con riders.
"""
from typing import Optional
from datetime import datetime
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.rider import (
    RiderCreate,
    RiderUpdate,
    RiderResponse,
    RiderListResponse,
    RiderDetailResponse,
    RiderCreateResponse,
    RiderAvailableResponse,
    LocationUpdate,
    LocationUpdateResponse,
    LocationHistory,
    LocationHistoryResponse
)
from app.services.rider_service import RiderService


class RiderController:
    """Controlador para operaciones de riders."""
    
    def __init__(self, db: Session):
        self.service = RiderService(db)
    
    def get_riders(
        self,
        page: int = 1,
        limit: int = 10,
        status: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> RiderListResponse:
        """Lista riders con paginación y filtros."""
        result = self.service.get_riders_paginated(page, limit, status, is_active)
        riders_response = [RiderResponse.model_validate(r) for r in result["riders"]]
        return RiderListResponse(
            riders=riders_response,
            total=result["total"],
            pages=result["pages"],
            currentPage=result["currentPage"]
        )
    
    def create_rider(self, rider_data: RiderCreate) -> RiderCreateResponse:
        """Crea un nuevo rider con vehículo opcional."""
        try:
            rider, vehicle = self.service.create_rider_with_vehicle(rider_data)
            rider_response = RiderResponse.model_validate(rider)
            return RiderCreateResponse(
                message="Repartidor creado exitosamente",
                rider=rider_response
            )
        except ValueError as e:
            error_message = str(e)
            if "requeridos" in error_message:
                status_code = status.HTTP_400_BAD_REQUEST
            elif "ya tiene" in error_message:
                status_code = status.HTTP_409_CONFLICT
            else:
                status_code = status.HTTP_400_BAD_REQUEST
            raise HTTPException(
                status_code=status_code,
                detail={"error": error_message}
            )
    
    def get_rider(self, rider_id: int) -> dict:
        """Obtiene un rider por ID con todas sus relaciones."""
        rider = self.service.get_rider_detail(rider_id)
        if not rider:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "Repartidor no encontrado"}
            )
        rider_response = RiderDetailResponse.model_validate(rider)
        return {"rider": rider_response}
    
    def update_rider(self, rider_id: int, rider_data: RiderUpdate) -> dict:
        """Actualiza un rider."""
        # Validar que haya algo que actualizar
        update_dict = rider_data.model_dump(exclude_unset=True)
        if not update_dict:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error": "No hay campos para actualizar"}
            )
        
        rider = self.service.update_rider(rider_id, rider_data)
        if not rider:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "Repartidor no encontrado"}
            )
        
        rider_response = RiderResponse.model_validate(rider)
        return {
            "message": "Estado actualizado",
            "rider": rider_response
        }
    
    def delete_rider(self, rider_id: int) -> dict:
        """Elimina un rider."""
        deleted = self.service.delete_rider(rider_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "Repartidor no encontrado"}
            )
        return {"message": "Repartidor eliminado exitosamente"}
    
    def get_available_riders(self) -> RiderAvailableResponse:
        """Obtiene riders disponibles."""
        riders = self.service.get_available_riders()
        riders_response = [RiderResponse.model_validate(r) for r in riders]
        return RiderAvailableResponse(
            riders=riders_response,
            count=len(riders_response)
        )
    
    def update_location_by_user(self, user_id: int, location_data: LocationUpdate) -> LocationUpdateResponse:
        """Actualiza la ubicación del rider autenticado."""
        # Obtener el rider del usuario
        rider = self.service.get_rider_by_user(user_id)
        if not rider:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"error": "Usuario no es un repartidor"}
            )
        
        try:
            updated_rider = self.service.update_location(rider.id, location_data)
            return LocationUpdateResponse(
                message="Ubicación actualizada",
                rider={
                    "id": updated_rider.id,
                    "currentLat": float(updated_rider.current_lat) if updated_rider.current_lat else None,
                    "currentLng": float(updated_rider.current_lng) if updated_rider.current_lng else None,
                    "lastLocationUpdate": updated_rider.last_location_update
                }
            )
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error": str(e)}
            )
    
    def get_location_history(
        self,
        rider_id: int,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        limit: int = 100
    ) -> LocationHistoryResponse:
        """Obtiene el historial de ubicaciones de un rider."""
        if not rider_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error": "riderId es requerido"}
            )
        
        history = self.service.get_location_history(rider_id, from_date, to_date, limit)
        history_response = [LocationHistory.model_validate(h) for h in history]
        return LocationHistoryResponse(history=history_response)
