"""
Capa de servicio para la lógica de negocio de órdenes.
"""
from typing import Optional, List
from sqlalchemy.orm import Session, joinedload
from app.models.order import Order
from app.models.customer import Customer
from app.models.user import User
from app.schemas.order import OrderCreate


class OrderService:
    """Servicio para manejar la lógica de negocio de órdenes."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_order(self, order_data: OrderCreate, user_id: int) -> Order:
        """
        Crea una nueva orden asociada al cliente autenticado.
        
        Proceso:
        1. Verifica autenticación del usuario
        2. Obtiene el cliente asociado al usuario
        3. Valida los datos de entrada
        4. Crea la orden con estado "pending"
        5. Asigna totalAmount igual a estimatedPrice
        6. Retorna la orden creada con información del cliente
        
        Args:
            order_data: Datos de la orden
            user_id: ID del usuario autenticado
            
        Returns:
            Orden creada
            
        Raises:
            ValueError: Si hay errores de validación
        """
        # Verificar que el usuario exista
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError("Usuario no encontrado")
        
        # Obtener el cliente asociado al usuario
        customer = self.db.query(Customer).filter(Customer.user_id == user_id).first()
        if not customer:
            raise ValueError("No hay cliente asociado a este usuario")
        
        # Validar direcciones
        if not order_data.pickup_address or not order_data.delivery_address:
            raise ValueError("Direcciones de recogida y entrega son requeridas")
        
        # Validar información de ruta
        if not order_data.distance_km or not order_data.estimated_time or not order_data.estimated_price:
            raise ValueError("Información de ruta incompleta")
        
        # Validar si es programada
        if order_data.is_scheduled:
            if not order_data.scheduled_date or not order_data.scheduled_time:
                raise ValueError("Fecha y hora son requeridas para órdenes programadas")
        
        # Crear la orden
        order = Order(
            customer_id=customer.id,
            pickup_address=order_data.pickup_address,
            delivery_address=order_data.delivery_address,
            is_scheduled=order_data.is_scheduled,
            scheduled_date=order_data.scheduled_date,
            scheduled_time=order_data.scheduled_time,
            distance_km=order_data.distance_km,
            estimated_time=order_data.estimated_time,
            estimated_price=order_data.estimated_price,
            total_amount=order_data.estimated_price,  # totalAmount = estimatedPrice
            status="pending"
        )
        
        self.db.add(order)
        self.db.commit()
        self.db.refresh(order)
        
        # Cargar relaciones
        order = self.db.query(Order).options(
            joinedload(Order.customer)
        ).filter(Order.id == order.id).first()
        
        return order
    
    def get_orders(
        self,
        user_id: int,
        status: Optional[str] = None,
        all_orders: bool = False
    ) -> List[Order]:
        """
        Obtiene órdenes del usuario autenticado o todas las órdenes.
        
        Filtros automáticos:
        - Usuario normal: Solo ve sus propias órdenes
        - Con all=true: Ve todas las órdenes del sistema
        - Con status: Filtra por estado específico
        
        Args:
            user_id: ID del usuario autenticado
            status: Filtro por estado
            all_orders: Si es True, obtiene todas las órdenes (admin)
            
        Returns:
            Lista de órdenes con relaciones
        """
        # Query base con relaciones
        query = self.db.query(Order).options(
            joinedload(Order.customer),
            joinedload(Order.rider).joinedload('user'),
            joinedload(Order.rider).joinedload('vehicle')
        )
        
        # Filtrar por usuario si no es all_orders
        if not all_orders:
            customer = self.db.query(Customer).filter(Customer.user_id == user_id).first()
            if customer:
                query = query.filter(Order.customer_id == customer.id)
        
        # Filtrar por estado si se proporciona
        if status:
            query = query.filter(Order.status == status)
        
        return query.all()
    
    def get_order_by_id(self, order_id: int) -> Optional[Order]:
        """
        Obtiene una orden por ID con todas sus relaciones.
        
        Args:
            order_id: ID de la orden
            
        Returns:
            Orden con relaciones o None
        """
        return self.db.query(Order).options(
            joinedload(Order.customer),
            joinedload(Order.rider).joinedload('user'),
            joinedload(Order.rider).joinedload('vehicle')
        ).filter(Order.id == order_id).first()
    
    def assign_rider_to_order(self, order_id: int, rider_id: int) -> Order:
        """
        Asigna un rider a una orden usando RiderService.
        
        Validaciones:
        - La orden debe existir
        - La orden debe estar en estado "pending"
        - El rider debe existir
        - El rider debe estar activo
        - El rider no debe estar en otra entrega
        
        Args:
            order_id: ID de la orden
            rider_id: ID del rider
            
        Returns:
            Orden actualizada con rider asignado
            
        Raises:
            ValueError: Si hay errores de validación
        """
        from app.services.rider_service import RiderService
        
        # Obtener la orden
        order = self.get_order_by_id(order_id)
        if not order:
            raise ValueError("Orden no encontrada")
        
        # Validar que esté pendiente
        if order.status != "pending":
            raise ValueError(f"La orden está en estado: {order.status}. Solo se pueden asignar órdenes pendientes.")
        
        # Usar RiderService para asignar
        rider_service = RiderService(self.db)
        rider_service.assign_order(rider_id, order_id)
        
        # Recargar la orden con las relaciones actualizadas
        self.db.refresh(order)
        order = self.get_order_by_id(order_id)
        
        return order
