"""
Controlador para manejar las peticiones HTTP relacionadas con usuarios.
"""
from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.user import UserCreate, UserUpdate, UserResponse, UserListResponse
from app.services.user_service import UserService


class UserController:
    """Controlador para operaciones CRUD de usuarios."""
    
    def __init__(self, db: Session):
        self.service = UserService(db)
    
    def get_users(
        self,
        page: int = 1,
        limit: int = 50,
        role_id: Optional[int] = None
    ) -> UserListResponse:
        """
        Lista usuarios con paginación y filtros.
        
        Args:
            page: Número de página
            limit: Usuarios por página
            role_id: Filtrar por ID de rol
            
        Returns:
            Lista paginada de usuarios
        """
        result = self.service.get_users_paginated(
            page=page,
            limit=limit,
            role_id=role_id
        )
        
        users_response = [
            UserResponse.model_validate(u) for u in result["users"]
        ]
        
        return UserListResponse(
            users=users_response,
            total=result["total"],
            pages=result["pages"],
            currentPage=result["currentPage"]
        )
    
    def create_user(self, user_data: UserCreate) -> UserResponse:
        """
        Crea un nuevo usuario.
        
        Args:
            user_data: Datos del usuario a crear
            
        Returns:
            Usuario creado
            
        Raises:
            HTTPException: Si hay un error en la creación
        """
        try:
            user = self.service.create_user(user_data)
            return UserResponse.model_validate(user)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al crear usuario: {str(e)}"
            )
    
    def get_user(self, user_id: int) -> UserResponse:
        """
        Obtiene un usuario por ID.
        
        Args:
            user_id: ID del usuario
            
        Returns:
            Usuario encontrado
            
        Raises:
            HTTPException: Si el usuario no existe
        """
        user = self.service.get_user(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuario no encontrado"
            )
        return UserResponse.model_validate(user)
    
    def update_user(self, user_id: int, user_data: UserUpdate) -> UserResponse:
        """
        Actualiza un usuario.
        
        Args:
            user_id: ID del usuario a actualizar
            user_data: Datos a actualizar
            
        Returns:
            Usuario actualizado
            
        Raises:
            HTTPException: Si el usuario no existe
        """
        try:
            user = self.service.update_user(user_id, user_data)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Usuario no encontrado"
                )
            return UserResponse.model_validate(user)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al actualizar usuario: {str(e)}"
            )
    
    def delete_user(self, user_id: int) -> dict:
        """
        Elimina un usuario.
        
        Args:
            user_id: ID del usuario a eliminar
            
        Returns:
            Mensaje de confirmación
            
        Raises:
            HTTPException: Si el usuario no existe
        """
        deleted = self.service.delete_user(user_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuario no encontrado"
            )
        return {"message": "Usuario eliminado exitosamente", "user_id": user_id}
