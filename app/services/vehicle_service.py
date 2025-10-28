"""
Capa de servicio para la lógica de negocio de vehículos.
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.vehicle import Vehicle
from app.schemas.vehicle import VehicleCreate, VehicleUpdate
from app.core.db_factory import RepositoryFactory


class VehicleService:
    """Servicio para manejar la lógica de negocio de vehículos."""
    
    def __init__(self, db: Session):
        self.db = db
        self.repository = RepositoryFactory.create_sqlalchemy_repository(db=db, model=Vehicle)
    
    def create_vehicle(self, vehicle_data: VehicleCreate) -> Vehicle:
        """
        Crea un nuevo vehículo.
        
        Args:
            vehicle_data: Datos del vehículo a crear
            
        Returns:
            Vehículo creado
            
        Raises:
            ValueError: Si el rider ya tiene un vehículo o la placa ya existe
        """
        # Verificar si el rider ya tiene un vehículo
        existing_rider = self.db.query(Vehicle).filter(
            Vehicle.rider_id == vehicle_data.rider_id
        ).first()
        if existing_rider:
            raise ValueError("El rider ya tiene un vehículo registrado")
        
        # Verificar si la placa ya existe
        existing_plate = self.db.query(Vehicle).filter(
            Vehicle.license_plate == vehicle_data.license_plate
        ).first()
        if existing_plate:
            raise ValueError("La placa ya está registrada")
        
        return self.repository.create(vehicle_data.model_dump())
    
    def get_vehicle(self, vehicle_id: int) -> Optional[Vehicle]:
        """Obtiene un vehículo por ID."""
        return self.repository.get(vehicle_id)
    
    def get_vehicle_by_rider(self, rider_id: int) -> Optional[Vehicle]:
        """Obtiene el vehículo de un rider."""
        return self.db.query(Vehicle).filter(Vehicle.rider_id == rider_id).first()
    
    def get_vehicle_by_plate(self, license_plate: str) -> Optional[Vehicle]:
        """Obtiene un vehículo por placa."""
        return self.db.query(Vehicle).filter(Vehicle.license_plate == license_plate).first()
    
    def get_all_vehicles(self, skip: int = 0, limit: int = 100) -> List[Vehicle]:
        """Obtiene todos los vehículos con paginación."""
        return self.repository.get_all(skip=skip, limit=limit)
    
    def update_vehicle(self, vehicle_id: int, vehicle_data: VehicleUpdate) -> Optional[Vehicle]:
        """Actualiza un vehículo."""
        vehicle = self.get_vehicle(vehicle_id)
        if not vehicle:
            return None
        
        update_dict = vehicle_data.model_dump(exclude_unset=True)
        
        # Verificar si se está cambiando la placa y si ya existe
        if "license_plate" in update_dict and update_dict["license_plate"] != vehicle.license_plate:
            existing = self.db.query(Vehicle).filter(
                Vehicle.license_plate == update_dict["license_plate"]
            ).first()
            if existing:
                raise ValueError("La placa ya está registrada")
        
        return self.repository.update(vehicle_id, update_dict)
    
    def delete_vehicle(self, vehicle_id: int) -> bool:
        """Elimina un vehículo."""
        return self.repository.delete(vehicle_id)
