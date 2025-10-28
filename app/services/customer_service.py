"""
Capa de servicio para la lógica de negocio de clientes.
"""
from typing import Optional, List, Tuple, Dict
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, or_
from passlib.context import CryptContext
from decimal import Decimal
from app.models.customer import Customer
from app.models.user import User
from app.models.order import Order
from app.schemas.customer import CustomerCreate, CustomerUpdate

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class CustomerService:
    """Servicio para manejar la lógica de negocio de clientes."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_customer_with_user(self, customer_data: CustomerCreate) -> Tuple[Customer, User]:
        """
        Crea un nuevo cliente Y su usuario asociado en una transacción atómica.
        
        Args:
            customer_data: Datos del cliente y usuario a crear
            
        Returns:
            Tupla (Cliente, Usuario) creados
            
        Raises:
            ValueError: Si hay errores de validación o duplicados
        """
        # Validar campos requeridos
        if not customer_data.name or not customer_data.lastname or not customer_data.dni:
            raise ValueError("Nombre, apellido y DNI son requeridos")
        
        # Validar DNI único
        existing_dni = self.db.query(Customer).filter(Customer.dni == customer_data.dni).first()
        if existing_dni:
            raise ValueError("Ya existe un cliente con este DNI")
        
        # Validar username único
        existing_username = self.db.query(User).filter(User.username == customer_data.username).first()
        if existing_username:
            raise ValueError("El username o email ya está en uso")
        
        # Validar email único
        existing_email = self.db.query(User).filter(User.email == customer_data.email).first()
        if existing_email:
            raise ValueError("El username o email ya está en uso")
        
        try:
            # Crear usuario
            user = User(
                username=customer_data.username,
                name=customer_data.name,
                email=customer_data.email,
                password=pwd_context.hash(customer_data.password),
                role_id=customer_data.role_id
            )
            self.db.add(user)
            self.db.flush()  # Para obtener user.id
            
            # Crear cliente
            customer = Customer(
                name=customer_data.name,
                lastname=customer_data.lastname,
                dni=customer_data.dni,
                address=customer_data.address,
                date_of_birth=customer_data.dob,
                user_id=user.id
            )
            self.db.add(customer)
            
            self.db.commit()
            self.db.refresh(user)
            self.db.refresh(customer)
            
            return (customer, user)
            
        except Exception as e:
            self.db.rollback()
            raise ValueError(f"Error al crear cliente y usuario: {str(e)}")
    
    def get_customers_paginated(
        self,
        page: int = 1,
        limit: int = 10,
        user_id: Optional[int] = None,
        search: Optional[str] = None
    ) -> Dict:
        """
        Obtiene clientes con paginación y filtros.
        
        Args:
            page: Número de página
            limit: Clientes por página
            user_id: Filtrar por ID de usuario
            search: Búsqueda por nombre, apellido o DNI
            
        Returns:
            Dict con customers, total, pages, currentPage
        """
        query = self.db.query(Customer).options(
            joinedload(Customer.user).joinedload(User.role)
        )
        
        # Filtro por user_id
        if user_id:
            query = query.filter(Customer.user_id == user_id)
        
        # Búsqueda por nombre, apellido o DNI
        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                or_(
                    Customer.name.ilike(search_pattern),
                    Customer.lastname.ilike(search_pattern),
                    Customer.dni.ilike(search_pattern)
                )
            )
        
        # Total de registros
        total = query.count()
        
        # Paginación
        skip = (page - 1) * limit
        customers = query.offset(skip).limit(limit).all()
        
        # Calcular total de páginas
        pages = (total + limit - 1) // limit if total > 0 else 0
        
        return {
            "customers": customers,
            "total": total,
            "pages": pages,
            "currentPage": page
        }
    
    def get_customer_by_id(self, customer_id: int) -> Optional[Customer]:
        """
        Obtiene un cliente por ID con sus relaciones.
        
        Args:
            customer_id: ID del cliente
            
        Returns:
            Cliente con user y orders, o None si no existe
        """
        return self.db.query(Customer).options(
            joinedload(Customer.user),
            joinedload(Customer.orders)
        ).filter(Customer.id == customer_id).first()
    
    def update_customer(self, customer_id: int, customer_data: CustomerUpdate) -> Optional[Customer]:
        """
        Actualiza un cliente existente.
        Solo permite actualizar: name, lastname, address, dob.
        NO se puede actualizar DNI ni userId.
        
        Args:
            customer_id: ID del cliente
            customer_data: Datos a actualizar
            
        Returns:
            Cliente actualizado o None si no existe
        """
        customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return None
        
        # Solo actualizar campos permitidos
        update_data = customer_data.model_dump(exclude_unset=True)
        
        for key, value in update_data.items():
            if hasattr(customer, key) and key not in ['dni', 'user_id']:
                # Mapear dob a date_of_birth
                if key == 'dob':
                    setattr(customer, 'date_of_birth', value)
                else:
                    setattr(customer, key, value)
        
        self.db.commit()
        self.db.refresh(customer)
        return customer
    
    def delete_customer_and_user(self, customer_id: int) -> Tuple[bool, Optional[str]]:
        """
        Elimina un cliente Y su usuario asociado.
        Solo permite eliminar si no tiene órdenes.
        
        Args:
            customer_id: ID del cliente
            
        Returns:
            Tupla (éxito, mensaje_error)
        """
        customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return (False, "Cliente no encontrado")
        
        # Verificar si tiene órdenes
        orders_count = self.db.query(Order).filter(Order.customer_id == customer_id).count()
        if orders_count > 0:
            return (False, f"No se puede eliminar el cliente porque tiene {orders_count} orden(es) asociada(s)")
        
        try:
            # Obtener user_id antes de eliminar
            user_id = customer.user_id
            
            # Eliminar cliente
            self.db.delete(customer)
            
            # Eliminar usuario
            user = self.db.query(User).filter(User.id == user_id).first()
            if user:
                self.db.delete(user)
            
            self.db.commit()
            return (True, None)
            
        except Exception as e:
            self.db.rollback()
            return (False, f"Error al eliminar: {str(e)}")
    
    def get_customer_stats(self, customer_id: int) -> Optional[Dict]:
        """
        Obtiene estadísticas de un cliente.
        
        Args:
            customer_id: ID del cliente
            
        Returns:
            Dict con estadísticas o None si el cliente no existe
        """
        customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return None
        
        # Total de órdenes
        total_orders = self.db.query(Order).filter(Order.customer_id == customer_id).count()
        
        # Órdenes completadas
        completed_orders = self.db.query(Order).filter(
            Order.customer_id == customer_id,
            Order.status == "completed"
        ).count()
        
        # Órdenes canceladas
        cancelled_orders = self.db.query(Order).filter(
            Order.customer_id == customer_id,
            Order.status == "cancelled"
        ).count()
        
        # Órdenes pendientes
        pending_orders = self.db.query(Order).filter(
            Order.customer_id == customer_id,
            Order.status == "pending"
        ).count()
        
        # Total gastado
        total_spent_result = self.db.query(func.sum(Order.total_amount)).filter(
            Order.customer_id == customer_id,
            Order.status == "completed"
        ).scalar()
        total_spent = float(total_spent_result) if total_spent_result else 0.0
        
        # Promedio por orden
        average_order_value = total_spent / completed_orders if completed_orders > 0 else 0.0
        
        # Fecha de última orden
        last_order = self.db.query(Order).filter(
            Order.customer_id == customer_id
        ).order_by(Order.created_at.desc()).first()
        last_order_date = last_order.created_at if last_order else None
        
        return {
            "totalOrders": total_orders,
            "completedOrders": completed_orders,
            "cancelledOrders": cancelled_orders,
            "pendingOrders": pending_orders,
            "totalSpent": round(total_spent, 2),
            "averageOrderValue": round(average_order_value, 2),
            "lastOrderDate": last_order_date
        }
