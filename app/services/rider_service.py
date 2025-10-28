"""
Capa de servicio para la lógica de negocio de riders.
"""
from typing import Optional, List, Tuple, Any
from sqlalchemy.orm import Session
from app.models.rider import Rider
from app.models.enums import RiderStatus
from app.schemas.rider import RiderCreate, RiderUpdate
from app.core.db_factory import RepositoryFactory


class RiderService:
    """Servicio para manejar la lógica de negocio de riders."""
    
    def __init__(self, db: Session):
        self.db = db
        self.repository = RepositoryFactory.create_sqlalchemy_repository(db=db, model=Rider)
    
    def get_riders_paginated(
        self,
        page: int = 1,
        limit: int = 10,
        status: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> dict:
        """
        Obtiene riders con paginación y filtros.
        
        Args:
            page: Número de página
            limit: Riders por página
            status: Filtrar por estado (IDLE, ON_DELIVERY, OFFLINE)
            is_active: Filtrar por activo/inactivo
            
        Returns:
            Dict con riders, total, pages, currentPage
        """
        from sqlalchemy.orm import joinedload
        from app.models.user import User
        from app.models.vehicle import Vehicle
        
        # Query base con relaciones
        query = self.db.query(Rider).options(
            joinedload(Rider.user).joinedload(User.role),
            joinedload(Rider.vehicle)
        )
        
        # Filtro por status
        if status:
            if status == "IDLE":
                query = query.filter(Rider.status == RiderStatus.IDLE)
            elif status == "ON_DELIVERY":
                query = query.filter(Rider.status == RiderStatus.ON_DELIVERY)
            elif status == "OFFLINE":
                query = query.filter(Rider.status == RiderStatus.OFFLINE)
        
        # Filtro por is_active
        if is_active is not None:
            query = query.filter(Rider.is_active == is_active)
        
        # Total de registros
        total = query.count()
        
        # Paginación
        skip = (page - 1) * limit
        riders = query.offset(skip).limit(limit).all()
        
        # Calcular total de páginas
        pages = (total + limit - 1) // limit if total > 0 else 0
        
        return {
            "riders": riders,
            "total": total,
            "pages": pages,
            "currentPage": page
        }
    
    def create_rider_with_vehicle(self, rider_data) -> Tuple[Rider, Optional[Any]]:
        """
        Crea un nuevo rider con vehículo opcional.
        
        Args:
            rider_data: Datos del rider (con vehicle opcional)
            
        Returns:
            Tupla (Rider, Vehicle opcional)
            
        Raises:
            ValueError: Si falta userId o phone, o si el user_id ya tiene rider
        """
        from app.models.vehicle import Vehicle
        
        # Validar campos requeridos
        if not rider_data.user_id or not rider_data.phone:
            raise ValueError("userId y phone son requeridos")
        
        # Verificar que el usuario no tenga ya un rider
        existing = self.db.query(Rider).filter(Rider.user_id == rider_data.user_id).first()
        if existing:
            raise ValueError("El usuario ya tiene un perfil de rider asociado")
        
        try:
            # Crear rider
            rider = Rider(
                user_id=rider_data.user_id,
                phone=rider_data.phone,
                license_number=rider_data.license_number,
                status=RiderStatus.IDLE,
                is_active=True,
                rating=5.0,
                total_deliveries=0,
                completed_orders=0
            )
            self.db.add(rider)
            self.db.flush()  # Para obtener rider.id
            
            # Crear vehículo si se proporcionó
            vehicle = None
            if rider_data.vehicle:
                vehicle = Vehicle(
                    rider_id=rider.id,
                    type=rider_data.vehicle.type,
                    brand=rider_data.vehicle.brand,
                    model=rider_data.vehicle.model,
                    year=rider_data.vehicle.year,
                    license_plate=rider_data.vehicle.license_plate,
                    color=rider_data.vehicle.color
                )
                self.db.add(vehicle)
            
            self.db.commit()
            self.db.refresh(rider)
            if vehicle:
                self.db.refresh(vehicle)
            
            return (rider, vehicle)
            
        except Exception as e:
            self.db.rollback()
            raise ValueError(f"Error al crear rider: {str(e)}")
    
    def get_rider_detail(self, rider_id: int) -> Optional[Rider]:
        """
        Obtiene un rider por ID con todas sus relaciones.
        
        Args:
            rider_id: ID del rider
            
        Returns:
            Rider con user, vehicle, orders o None
        """
        from sqlalchemy.orm import joinedload
        
        return self.db.query(Rider).options(
            joinedload(Rider.user),
            joinedload(Rider.vehicle),
            joinedload(Rider.orders)
        ).filter(Rider.id == rider_id).first()
    
    def update_location(self, rider_id: int, location_data) -> Rider:
        """
        Actualiza la ubicación en tiempo real del rider.
        
        Args:
            rider_id: ID del rider
            location_data: Datos de ubicación (lat, lng, speed, etc.)
            
        Returns:
            Rider actualizado
            
        Raises:
            ValueError: Si falta lat o lng
        """
        from datetime import datetime
        from app.models.rider_location import RiderLocation
        
        if not location_data.lat or not location_data.lng:
            raise ValueError("lat y lng son requeridos")
        
        rider = self.get_rider(rider_id)
        if not rider:
            raise ValueError("Rider no encontrado")
        
        # Actualizar ubicación actual del rider
        rider.current_lat = location_data.lat
        rider.current_lng = location_data.lng
        rider.last_location_update = datetime.utcnow()
        
        # Crear registro en historial
        location = RiderLocation(
            rider_id=rider_id,
            lat=location_data.lat,
            lng=location_data.lng,
            speed=location_data.speed,
            heading=location_data.heading,
            accuracy=location_data.accuracy,
            battery=location_data.battery,
            source=location_data.source,
            timestamp=datetime.utcnow()
        )
        self.db.add(location)
        
        self.db.commit()
        self.db.refresh(rider)
        
        return rider
    
    def get_location_history(
        self,
        rider_id: int,
        from_date: Optional[Any] = None,
        to_date: Optional[Any] = None,
        limit: int = 100
    ) -> List[Any]:
        """
        Obtiene el historial de ubicaciones de un rider.
        
        Args:
            rider_id: ID del rider
            from_date: Fecha desde (opcional)
            to_date: Fecha hasta (opcional)
            limit: Máximo de registros
            
        Returns:
            Lista de ubicaciones
        """
        from app.models.rider_location import RiderLocation
        
        query = self.db.query(RiderLocation).filter(
            RiderLocation.rider_id == rider_id
        )
        
        if from_date:
            query = query.filter(RiderLocation.timestamp >= from_date)
        
        if to_date:
            query = query.filter(RiderLocation.timestamp <= to_date)
        
        return query.order_by(RiderLocation.timestamp.desc()).limit(limit).all()
    
    def create_rider_old(self, rider_data: RiderCreate) -> Rider:
        """
        Crea un nuevo rider.
        
        Args:
            rider_data: Datos del rider a crear
            
        Returns:
            Rider creado
            
        Raises:
            ValueError: Si el user_id ya tiene un rider asociado
        """
        existing = self.db.query(Rider).filter(Rider.user_id == rider_data.user_id).first()
        if existing:
            raise ValueError("El usuario ya tiene un perfil de rider asociado")
        
        return self.repository.create(rider_data.model_dump())
    
    def get_rider(self, rider_id: int) -> Optional[Rider]:
        """Obtiene un rider por ID."""
        return self.repository.get(rider_id)
    
    def get_rider_by_user(self, user_id: int) -> Optional[Rider]:
        """Obtiene un rider por ID de usuario."""
        return self.db.query(Rider).filter(Rider.user_id == user_id).first()
    
    def get_all_riders(self, skip: int = 0, limit: int = 100) -> List[Rider]:
        """Obtiene todos los riders con paginación."""
        return self.repository.get_all(skip=skip, limit=limit)
    
    def get_available_riders(self) -> List[Rider]:
        """Obtiene riders disponibles (activos y en estado IDLE)."""
        return self.db.query(Rider).filter(
            Rider.is_active == True,
            Rider.status == RiderStatus.IDLE
        ).all()
    
    def get_riders_by_status(self, status: RiderStatus) -> List[Rider]:
        """Obtiene riders por estado."""
        return self.db.query(Rider).filter(Rider.status == status).all()
    
    def update_rider(self, rider_id: int, rider_data: RiderUpdate) -> Optional[Rider]:
        """Actualiza un rider."""
        rider = self.get_rider(rider_id)
        if not rider:
            return None
        
        update_dict = rider_data.model_dump(exclude_unset=True)
        return self.repository.update(rider_id, update_dict)
    
    def update_rider_status(self, rider_id: int, status: RiderStatus) -> Optional[Rider]:
        """Actualiza el estado de un rider."""
        return self.repository.update(rider_id, {"status": status})
    
    def increment_completed_orders(self, rider_id: int) -> Optional[Rider]:
        """Incrementa el contador de órdenes completadas."""
        rider = self.get_rider(rider_id)
        if rider:
            rider.completed_orders += 1
            self.db.commit()
            self.db.refresh(rider)
        return rider
    
    def delete_rider(self, rider_id: int) -> bool:
        """Elimina un rider."""
        return self.repository.delete(rider_id)
    
    def assign_order(self, rider_id: int, order_id: int) -> Rider:
        """
        Asigna una orden a un rider.
        
        Este método:
        - Actualiza el estado del rider a ON_DELIVERY
        - Asigna el riderId a la orden
        - Cambia el estado de la orden a "assigned"
        
        Args:
            rider_id: ID del rider
            order_id: ID de la orden
            
        Returns:
            Rider actualizado
            
        Raises:
            ValueError: Si el rider no existe o no está disponible
        """
        from app.models.order import Order
        
        rider = self.get_rider(rider_id)
        if not rider:
            raise ValueError("Rider no encontrado")
        
        if not rider.is_active:
            raise ValueError("El rider no está activo")
        
        if rider.status == RiderStatus.ON_DELIVERY:
            raise ValueError("El rider ya está en una entrega")
        
        # Obtener la orden
        order = self.db.query(Order).filter(Order.id == order_id).first()
        if not order:
            raise ValueError("Orden no encontrada")
        
        # Actualizar rider
        rider.status = RiderStatus.ON_DELIVERY
        
        # Actualizar orden
        order.rider_id = rider_id
        order.status = "assigned"
        
        self.db.commit()
        self.db.refresh(rider)
        self.db.refresh(order)
        
        return rider
