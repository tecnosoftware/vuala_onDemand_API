"""
Capa de servicio para la lógica de negocio de roles.
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.role import Role
from app.schemas.role import RoleCreate, RoleUpdate
from app.core.db_factory import RepositoryFactory


class RoleService:
    """Servicio para manejar la lógica de negocio de roles."""
    
    def __init__(self, db: Session):
        self.db = db
        self.repository = RepositoryFactory.create_sqlalchemy_repository(db=db, model=Role)
    
    def create_role(self, role_data: RoleCreate) -> Role:
        """
        Crea un nuevo rol.
        
        Args:
            role_data: Datos del rol a crear
            
        Returns:
            Rol creado
            
        Raises:
            ValueError: Si el nombre ya existe
        """
        existing_role = self.db.query(Role).filter(Role.name == role_data.name).first()
        if existing_role:
            raise ValueError("El nombre del rol ya existe")
        
        return self.repository.create(role_data.model_dump())
    
    def get_role(self, role_id: int) -> Optional[Role]:
        """Obtiene un rol por ID."""
        return self.repository.get(role_id)
    
    def get_role_by_name(self, name: str) -> Optional[Role]:
        """Obtiene un rol por nombre."""
        return self.db.query(Role).filter(Role.name == name).first()
    
    def get_all_roles(self, skip: int = 0, limit: int = 100) -> List[Role]:
        """Obtiene todos los roles con paginación."""
        return self.repository.get_all(skip=skip, limit=limit)
    
    def update_role(self, role_id: int, role_data: RoleUpdate) -> Optional[Role]:
        """Actualiza un rol."""
        role = self.get_role(role_id)
        if not role:
            return None
        
        update_dict = role_data.model_dump(exclude_unset=True)
        
        # Verificar si se está cambiando el nombre y si ya existe
        if "name" in update_dict and update_dict["name"] != role.name:
            existing = self.db.query(Role).filter(Role.name == update_dict["name"]).first()
            if existing:
                raise ValueError("El nombre del rol ya existe")
        
        return self.repository.update(role_id, update_dict)
    
    def delete_role(self, role_id: int) -> bool:
        """Elimina un rol."""
        return self.repository.delete(role_id)
