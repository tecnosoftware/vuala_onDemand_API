"""
Controlador para manejar las peticiones HTTP relacionadas con roles.
"""
from typing import List
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.role import RoleCreate, RoleUpdate, RoleResponse, RoleList
from app.services.role_service import RoleService


class RoleController:
    """Controlador para operaciones CRUD de roles."""
    
    def __init__(self, db: Session):
        self.service = RoleService(db)
    
    def create_role(self, role_data: RoleCreate) -> RoleResponse:
        """Crea un nuevo rol."""
        try:
            role = self.service.create_role(role_data)
            return RoleResponse.model_validate(role)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al crear rol: {str(e)}"
            )
    
    def get_role(self, role_id: int) -> RoleResponse:
        """Obtiene un rol por ID."""
        role = self.service.get_role(role_id)
        if not role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rol no encontrado"
            )
        return RoleResponse.model_validate(role)
    
    def get_all_roles(self, skip: int = 0, limit: int = 100) -> RoleList:
        """Obtiene todos los roles con paginación."""
        roles = self.service.get_all_roles(skip=skip, limit=limit)
        roles_response = [RoleResponse.model_validate(role) for role in roles]
        return RoleList(total=len(roles_response), roles=roles_response)
    
    def update_role(self, role_id: int, role_data: RoleUpdate) -> RoleResponse:
        """Actualiza un rol."""
        try:
            role = self.service.update_role(role_id, role_data)
            if not role:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Rol no encontrado"
                )
            return RoleResponse.model_validate(role)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al actualizar rol: {str(e)}"
            )
    
    def delete_role(self, role_id: int) -> dict:
        """Elimina un rol."""
        deleted = self.service.delete_role(role_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Rol no encontrado"
            )
        return {"message": "Rol eliminado exitosamente", "role_id": role_id}
