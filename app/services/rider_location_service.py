"""
Capa de servicio para la lógica de negocio de ubicaciones de riders.
"""
from typing import Optional, List
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.rider_location import RiderLastLocation, RiderLocation
from app.schemas.rider_location import (
    RiderLastLocationCreate,
    RiderLastLocationUpdate,
    RiderLocationCreate
)


class RiderLocationService:
    """Servicio para manejar la lógica de negocio de ubicaciones de riders."""
    
    def __init__(self, db: Session):
        self.db = db
    
    # Métodos para RiderLastLocation (última ubicación)
    
    def update_last_location(self, location_data: RiderLastLocationUpdate, rider_id: int) -> RiderLastLocation:
        """
        Actualiza o crea la última ubicación de un rider.
        
        Args:
            location_data: Datos de la ubicación
            rider_id: ID del rider
            
        Returns:
            Última ubicación actualizada
        """
        last_location = self.db.query(RiderLastLocation).filter(
            RiderLastLocation.rider_id == rider_id
        ).first()
        
        location_dict = location_data.model_dump()
        
        if last_location:
            # Actualizar ubicación existente
            for key, value in location_dict.items():
                setattr(last_location, key, value)
            self.db.commit()
            self.db.refresh(last_location)
        else:
            # Crear nueva ubicación
            location_dict["rider_id"] = rider_id
            last_location = RiderLastLocation(**location_dict)
            self.db.add(last_location)
            self.db.commit()
            self.db.refresh(last_location)
        
        return last_location
    
    def get_last_location(self, rider_id: int) -> Optional[RiderLastLocation]:
        """Obtiene la última ubicación de un rider."""
        return self.db.query(RiderLastLocation).filter(
            RiderLastLocation.rider_id == rider_id
        ).first()
    
    def delete_last_location(self, rider_id: int) -> bool:
        """Elimina la última ubicación de un rider."""
        last_location = self.get_last_location(rider_id)
        if last_location:
            self.db.delete(last_location)
            self.db.commit()
            return True
        return False
    
    # Métodos para RiderLocation (historial)
    
    def create_location_history(self, location_data: RiderLocationCreate) -> RiderLocation:
        """Crea un registro en el historial de ubicaciones."""
        location = RiderLocation(**location_data.model_dump())
        self.db.add(location)
        self.db.commit()
        self.db.refresh(location)
        return location
    
    def get_location_history(
        self,
        rider_id: int,
        skip: int = 0,
        limit: int = 100,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[RiderLocation]:
        """
        Obtiene el historial de ubicaciones de un rider.
        
        Args:
            rider_id: ID del rider
            skip: Cantidad de registros a saltar
            limit: Límite de registros
            start_date: Fecha de inicio del filtro
            end_date: Fecha de fin del filtro
            
        Returns:
            Lista de ubicaciones
        """
        query = self.db.query(RiderLocation).filter(RiderLocation.rider_id == rider_id)
        
        if start_date:
            query = query.filter(RiderLocation.ts >= start_date)
        if end_date:
            query = query.filter(RiderLocation.ts <= end_date)
        
        return query.order_by(RiderLocation.ts.desc()).offset(skip).limit(limit).all()
    
    def get_recent_locations(self, rider_id: int, minutes: int = 60) -> List[RiderLocation]:
        """Obtiene las ubicaciones recientes de un rider en los últimos N minutos."""
        since = datetime.utcnow() - timedelta(minutes=minutes)
        return self.db.query(RiderLocation).filter(
            RiderLocation.rider_id == rider_id,
            RiderLocation.ts >= since
        ).order_by(RiderLocation.ts.desc()).all()
    
    def delete_old_locations(self, days: int = 30) -> int:
        """
        Elimina ubicaciones antiguas del historial.
        
        Args:
            days: Días de antigüedad
            
        Returns:
            Cantidad de registros eliminados
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        deleted = self.db.query(RiderLocation).filter(
            RiderLocation.ts < cutoff_date
        ).delete()
        self.db.commit()
        return deleted
