"""
Capa de servicio para la lógica de negocio de usuarios.
"""
from typing import Optional, List, Dict
from sqlalchemy.orm import Session, joinedload
import bcrypt
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.db_factory import RepositoryFactory


class UserService:
    """Servicio para manejar la lógica de negocio de usuarios."""
    
    def __init__(self, db: Session):
        self.db = db
        self.repository = RepositoryFactory.create_sqlalchemy_repository(db=db, model=User)
    
    def _hash_password(self, password: str) -> str:
        """Hashea una contraseña."""
        password_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt(rounds=12)
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode('utf-8')
    
    def _verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verifica una contraseña."""
        try:
            password_bytes = plain_password.encode('utf-8')
            hash_bytes = hashed_password.encode('utf-8')
            return bcrypt.checkpw(password_bytes, hash_bytes)
        except Exception as e:
            print(f"Error verificando contraseña: {e}")
            return False
    
    def create_user(self, user_data: UserCreate) -> User:
        """
        Crea un nuevo usuario.
        
        Args:
            user_data: Datos del usuario a crear
            
        Returns:
            Usuario creado
            
        Raises:
            ValueError: Si el email o username ya existen
        """
        # Verificar si el email ya existe
        existing_user = self.db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            raise ValueError("El email ya está registrado")
        
        # Verificar si el username ya existe
        existing_user = self.db.query(User).filter(User.username == user_data.username).first()
        if existing_user:
            raise ValueError("El username ya está en uso")
        
        # Crear el usuario con la contraseña hasheada
        user_dict = user_data.model_dump(exclude={"password"})
        user_dict["password"] = self._hash_password(user_data.password)
        
        return self.repository.create(user_dict)
    
    def get_users_paginated(
        self,
        page: int = 1,
        limit: int = 50,
        role_id: Optional[int] = None
    ) -> Dict:
        """
        Obtiene usuarios con paginación y filtros.
        
        Args:
            page: Número de página
            limit: Usuarios por página
            role_id: Filtrar por ID de rol
            
        Returns:
            Dict con users, total, pages, currentPage
        """
        # Query base con relación de role
        query = self.db.query(User).options(
            joinedload(User.role)
        )
        
        # Filtro por role_id
        if role_id:
            query = query.filter(User.role_id == role_id)
        
        # Ordenar por fecha de creación descendente
        query = query.order_by(User.created_at.desc())
        
        # Total de registros
        total = query.count()
        
        # Paginación
        skip = (page - 1) * limit
        users = query.offset(skip).limit(limit).all()
        
        # Calcular total de páginas
        pages = (total + limit - 1) // limit if total > 0 else 0
        
        return {
            "users": users,
            "total": total,
            "pages": pages,
            "currentPage": page
        }
    
    def get_user(self, user_id: int) -> Optional[User]:
        """Obtiene un usuario por ID."""
        return self.repository.get(user_id)
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """Obtiene un usuario por email."""
        return self.db.query(User).filter(User.email == email).first()
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """Obtiene un usuario por username."""
        return self.db.query(User).filter(User.username == username).first()
    
    def get_all_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Obtiene todos los usuarios con paginación."""
        return self.repository.get_all(skip=skip, limit=limit)
    
    def update_user(self, user_id: int, user_data: UserUpdate) -> Optional[User]:
        """
        Actualiza un usuario.
        
        Args:
            user_id: ID del usuario a actualizar
            user_data: Datos a actualizar
            
        Returns:
            Usuario actualizado o None si no existe
        """
        user = self.get_user(user_id)
        if not user:
            return None
        
        update_dict = user_data.model_dump(exclude_unset=True)
        
        # Si se actualiza la contraseña, hashearla
        if "password" in update_dict:
            update_dict["hashed_password"] = self._hash_password(update_dict.pop("password"))
        
        return self.repository.update(user_id, update_dict)
    
    def delete_user(self, user_id: int) -> bool:
        """Elimina un usuario."""
        return self.repository.delete(user_id)
    
    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """
        Autentica un usuario.
        
        Args:
            username: Username o email del usuario
            password: Contraseña del usuario
            
        Returns:
            Usuario si la autenticación es exitosa, None en caso contrario
        """
        user = self.get_user_by_username(username)
        if not user:
            user = self.get_user_by_email(username)
        
        if not user:
            return None
        
        if not self._verify_password(password, user.password):
            return None
        
        return user
