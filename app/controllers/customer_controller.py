"""
Controlador para manejar las peticiones HTTP relacionadas con clientes.
"""
from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.customer import (
    CustomerCreate,
    CustomerUpdate,
    CustomerResponse,
    CustomerListResponse,
    CustomerDetailResponse,
    CustomerCreateResponse,
    CustomerStats
)
from app.services.customer_service import CustomerService


class CustomerController:
    """Controlador para operaciones CRUD de clientes."""
    
    def __init__(self, db: Session):
        self.service = CustomerService(db)
    
    def get_customers(
        self,
        page: int = 1,
        limit: int = 10,
        user_id: Optional[int] = None,
        search: Optional[str] = None
    ) -> CustomerListResponse:
        """
        Lista clientes con paginación y filtros.
        
        Args:
            page: Número de página
            limit: Clientes por página
            user_id: Filtrar por ID de usuario
            search: Búsqueda por nombre, apellido o DNI
            
        Returns:
            Lista paginada de clientes
        """
        result = self.service.get_customers_paginated(
            page=page,
            limit=limit,
            user_id=user_id,
            search=search
        )
        
        customers_response = [
            CustomerResponse.model_validate(c) for c in result["customers"]
        ]
        
        return CustomerListResponse(
            customers=customers_response,
            total=result["total"],
            pages=result["pages"],
            currentPage=result["currentPage"]
        )
    
    def create_customer(self, customer_data: CustomerCreate) -> CustomerCreateResponse:
        """
        Crea un nuevo cliente Y su usuario asociado.
        
        Args:
            customer_data: Datos del cliente y usuario
            
        Returns:
            Cliente y usuario creados
            
        Raises:
            HTTPException: Si hay errores de validación o duplicados
        """
        try:
            customer, user = self.service.create_customer_with_user(customer_data)
            
            # Preparar respuesta
            customer_response = CustomerResponse.model_validate(customer)
            
            return CustomerCreateResponse(
                message="Cliente y usuario creados exitosamente",
                customer=customer_response,
                user={
                    "id": user.id,
                    "username": user.username,
                    "email": user.email
                }
            )
            
        except ValueError as e:
            error_message = str(e)
            
            # Determinar código de estado según el error
            if "ya existe" in error_message.lower() or "ya está en uso" in error_message.lower():
                status_code = status.HTTP_409_CONFLICT
            else:
                status_code = status.HTTP_400_BAD_REQUEST
            
            raise HTTPException(
                status_code=status_code,
                detail={"error": error_message}
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={"error": f"Error al crear cliente: {str(e)}"}
            )
    
    def get_customer(self, customer_id: int) -> dict:
        """
        Obtiene un cliente por ID con sus órdenes.
        
        Args:
            customer_id: ID del cliente
            
        Returns:
            Cliente con sus órdenes
            
        Raises:
            HTTPException: Si el cliente no existe o el ID es inválido
        """
        # Validar ID
        if customer_id <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error": "ID de cliente inválido"}
            )
        
        customer = self.service.get_customer_by_id(customer_id)
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "Cliente no encontrado"}
            )
        
        customer_response = CustomerDetailResponse.model_validate(customer)
        return {"customer": customer_response}
    
    def update_customer(self, customer_id: int, customer_data: CustomerUpdate) -> dict:
        """
        Actualiza un cliente.
        Solo permite actualizar: name, lastname, address, dob.
        
        Args:
            customer_id: ID del cliente
            customer_data: Datos a actualizar
            
        Returns:
            Cliente actualizado
            
        Raises:
            HTTPException: Si el cliente no existe
        """
        customer = self.service.update_customer(customer_id, customer_data)
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "Cliente no encontrado"}
            )
        
        customer_response = CustomerResponse.model_validate(customer)
        return {
            "message": "Cliente actualizado exitosamente",
            "customer": customer_response
        }
    
    def delete_customer(self, customer_id: int) -> dict:
        """
        Elimina un cliente Y su usuario asociado.
        Solo permite eliminar si no tiene órdenes.
        
        Args:
            customer_id: ID del cliente
            
        Returns:
            Mensaje de éxito
            
        Raises:
            HTTPException: Si hay errores
        """
        success, error_message = self.service.delete_customer_and_user(customer_id)
        
        if not success:
            # Determinar código de estado
            if "no encontrado" in error_message.lower():
                status_code = status.HTTP_404_NOT_FOUND
            else:
                status_code = status.HTTP_400_BAD_REQUEST
            
            raise HTTPException(
                status_code=status_code,
                detail={"error": error_message}
            )
        
        return {"message": "Cliente y usuario eliminados exitosamente"}
    
    def get_customer_stats(self, customer_id: int) -> dict:
        """
        Obtiene estadísticas de un cliente.
        
        Args:
            customer_id: ID del cliente
            
        Returns:
            Estadísticas del cliente
            
        Raises:
            HTTPException: Si el cliente no existe
        """
        stats = self.service.get_customer_stats(customer_id)
        if stats is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "Cliente no encontrado"}
            )
        
        return {"stats": CustomerStats(**stats)}
