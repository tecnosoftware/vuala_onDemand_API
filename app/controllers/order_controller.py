"""
Controlador para manejar las peticiones HTTP relacionadas con órdenes.
"""
from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.order import (
    OrderCreate,
    OrderCreateResponse,
    OrderListResponse,
    OrderResponse,
    AssignRiderRequest,
    AssignRiderResponse
)
from app.services.order_service import OrderService


class OrderController:
    """Controlador para operaciones de órdenes."""
    
    def __init__(self, db: Session):
        self.service = OrderService(db)
    
    def create_order(self, order_data: OrderCreate, user_id: int) -> OrderCreateResponse:
        """
        Crea una nueva orden asociada al cliente autenticado.
        
        Args:
            order_data: Datos de la orden
            user_id: ID del usuario autenticado
            
        Returns:
            Respuesta con la orden creada
            
        Raises:
            HTTPException: Si hay errores de validación
        """
        try:
            order = self.service.create_order(order_data, user_id)
            order_response = OrderResponse.model_validate(order)
            
            return OrderCreateResponse(
                success=True,
                order=order_response
            )
            
        except ValueError as e:
            error_message = str(e)
            
            # Determinar código de estado
            if "Usuario no encontrado" in error_message:
                status_code = status.HTTP_404_NOT_FOUND
            elif "No autenticado" in error_message:
                status_code = status.HTTP_401_UNAUTHORIZED
            else:
                status_code = status.HTTP_400_BAD_REQUEST
            
            raise HTTPException(
                status_code=status_code,
                detail={"error": error_message}
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={"error": f"Error al crear orden: {str(e)}"}
            )
    
    def get_orders(
        self,
        user_id: int,
        status: Optional[str] = None,
        all_orders: bool = False
    ) -> OrderListResponse:
        """
        Obtiene órdenes del usuario autenticado o todas las órdenes.
        
        Args:
            user_id: ID del usuario autenticado
            status: Filtro por estado
            all_orders: Si es True, obtiene todas (admin)
            
        Returns:
            Lista de órdenes
        """
        try:
            orders = self.service.get_orders(
                user_id=user_id,
                status=status,
                all_orders=all_orders
            )
            
            orders_response = [
                OrderResponse.model_validate(order) for order in orders
            ]
            
            return OrderListResponse(orders=orders_response)
            
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": str(e)}
            )
    
    def assign_rider(self, order_id: int, assign_data: AssignRiderRequest) -> AssignRiderResponse:
        """
        Asigna un rider a una orden pendiente.
        
        Args:
            order_id: ID de la orden
            assign_data: Datos de asignación (riderId)
            
        Returns:
            Respuesta con orden asignada
            
        Raises:
            HTTPException: Si hay errores de validación
        """
        # Validar ID de orden
        if order_id <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error": "ID de orden inválido"}
            )
        
        # Validar que riderId esté presente
        if not assign_data.rider_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error": "ID de rider requerido"}
            )
        
        try:
            order = self.service.assign_rider_to_order(order_id, assign_data.rider_id)
            order_response = OrderResponse.model_validate(order)
            
            return AssignRiderResponse(
                success=True,
                message="Orden asignada correctamente",
                order=order_response
            )
            
        except ValueError as e:
            error_message = str(e)
            
            # Determinar código de estado
            if "no encontrad" in error_message.lower():
                status_code = status.HTTP_404_NOT_FOUND
            else:
                status_code = status.HTTP_400_BAD_REQUEST
            
            raise HTTPException(
                status_code=status_code,
                detail={"error": error_message}
            )
