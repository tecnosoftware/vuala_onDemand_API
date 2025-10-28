"""
Capa de servicio para la lógica de negocio de perfil de usuario.
"""
from typing import Optional
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from app.models.user import User
from app.schemas.profile import ProfileUpdateRequest, ChangePasswordRequest


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class ProfileService:
    """Servicio para manejar la lógica de negocio de perfil."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_profile(self, user_id: int) -> Optional[User]:
        """
        Obtiene el perfil del usuario autenticado.
        
        Args:
            user_id: ID del usuario autenticado
            
        Returns:
            Usuario con su información de perfil
        """
        return self.db.query(User).filter(User.id == user_id).first()
    
    def update_profile(self, user_id: int, profile_data: ProfileUpdateRequest) -> User:
        """
        Actualiza la información del perfil del usuario.
        
        Campos actualizables:
        - name
        - username (validando unicidad)
        - avatar
        
        Args:
            user_id: ID del usuario autenticado
            profile_data: Datos a actualizar
            
        Returns:
            Usuario actualizado
            
        Raises:
            ValueError: Si hay errores de validación
        """
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError("Usuario no encontrado")
        
        # Validar username único si se está cambiando
        if profile_data.username and profile_data.username != user.username:
            existing_user = self.db.query(User).filter(
                User.username == profile_data.username,
                User.id != user_id
            ).first()
            if existing_user:
                raise ValueError("El nombre de usuario ya está en uso")
        
        # Actualizar solo los campos enviados
        update_data = profile_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if hasattr(user, key):
                setattr(user, key, value)
        
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def change_password(
        self,
        user_id: int,
        password_data: ChangePasswordRequest
    ) -> bool:
        """
        Cambia la contraseña del usuario.
        
        Proceso:
        1. Verifica autenticación del usuario
        2. Valida que todos los campos estén presentes
        3. Verifica que las contraseñas nuevas coincidan
        4. Obtiene el usuario de la base de datos con su password hash
        5. Compara la contraseña actual con bcrypt
        6. Hashea la nueva contraseña con bcrypt (salt: 10)
        7. Actualiza el password en la base de datos
        
        Args:
            user_id: ID del usuario autenticado
            password_data: Datos de cambio de contraseña
            
        Returns:
            True si se cambió exitosamente
            
        Raises:
            ValueError: Si hay errores de validación
        """
        # Validar que todos los campos estén presentes
        if not password_data.current_password or not password_data.new_password or not password_data.confirm_password:
            raise ValueError("Todos los campos son requeridos")
        
        # Validar que las contraseñas nuevas coincidan
        if password_data.new_password != password_data.confirm_password:
            raise ValueError("Las contraseñas no coinciden")
        
        # Obtener usuario con password
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError("Usuario no encontrado")
        
        # Validar que el usuario tenga contraseña (no OAuth)
        if not user.password:
            raise ValueError("Usuario no encontrado")
        
        # Verificar contraseña actual
        if not pwd_context.verify(password_data.current_password, user.password):
            raise ValueError("La contraseña actual es incorrecta")
        
        # Hashear nueva contraseña (salt: 10)
        new_password_hash = pwd_context.using(rounds=10).hash(password_data.new_password)
        
        # Actualizar contraseña
        user.password = new_password_hash
        self.db.commit()
        
        return True
