"""
Controlador para manejar las peticiones HTTP relacionadas con perfil de usuario.
"""
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.profile import (
    ProfileGetResponse,
    ProfileResponse,
    ProfileUpdateRequest,
    ProfileUpdateResponse,
    ChangePasswordRequest,
    ChangePasswordResponse
)
from app.services.profile_service import ProfileService


class ProfileController:
    """Controlador para operaciones de perfil de usuario."""
    
    def __init__(self, db: Session):
        self.service = ProfileService(db)
    
    def get_profile(self, user_id: int) -> ProfileGetResponse:
        """
        Obtiene la información del perfil del usuario autenticado.
        
        Args:
            user_id: ID del usuario autenticado
            
        Returns:
            Información del perfil
            
        Raises:
            HTTPException: Si el usuario no existe
        """
        user = self.service.get_profile(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "Usuario no encontrado"}
            )
        
        user_response = ProfileResponse.model_validate(user)
        return ProfileGetResponse(user=user_response)
    
    def update_profile(
        self,
        user_id: int,
        profile_data: ProfileUpdateRequest
    ) -> ProfileUpdateResponse:
        """
        Actualiza la información del perfil del usuario.
        
        Args:
            user_id: ID del usuario autenticado
            profile_data: Datos a actualizar
            
        Returns:
            Perfil actualizado
            
        Raises:
            HTTPException: Si hay errores de validación
        """
        try:
            user = self.service.update_profile(user_id, profile_data)
            user_response = ProfileResponse.model_validate(user)
            
            return ProfileUpdateResponse(
                success=True,
                message="Perfil actualizado correctamente",
                user=user_response
            )
            
        except ValueError as e:
            error_message = str(e)
            
            # Determinar código de estado
            if "Usuario no encontrado" in error_message:
                status_code = status.HTTP_404_NOT_FOUND
            else:
                status_code = status.HTTP_400_BAD_REQUEST
            
            raise HTTPException(
                status_code=status_code,
                detail={"error": error_message}
            )
    
    def change_password(
        self,
        user_id: int,
        password_data: ChangePasswordRequest
    ) -> ChangePasswordResponse:
        """
        Cambia la contraseña del usuario.
        
        Args:
            user_id: ID del usuario autenticado
            password_data: Datos de cambio de contraseña
            
        Returns:
            Respuesta de éxito
            
        Raises:
            HTTPException: Si hay errores de validación
        """
        try:
            self.service.change_password(user_id, password_data)
            
            return ChangePasswordResponse(
                success=True,
                message="Contraseña actualizada correctamente"
            )
            
        except ValueError as e:
            error_message = str(e)
            
            # Determinar código de estado
            if "Usuario no encontrado" in error_message:
                status_code = status.HTTP_404_NOT_FOUND
            else:
                status_code = status.HTTP_400_BAD_REQUEST
            
            raise HTTPException(
                status_code=status_code,
                detail={"error": error_message}
            )
