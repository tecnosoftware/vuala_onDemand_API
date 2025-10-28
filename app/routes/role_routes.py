"""
Rutas de la API para roles.
"""
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.controllers.role_controller import RoleController
from app.schemas.role import RoleCreate, RoleUpdate, RoleResponse, RoleList


router = APIRouter(
    prefix="/roles",
    tags=["roles"],
    responses={404: {"description": "No encontrado"}}
)


@router.post(
    "/",
    response_model=RoleResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear nuevo rol",
    description="Crea un nuevo rol en el sistema"
)
def create_role(
    role_data: RoleCreate,
    db: Session = Depends(get_db)
):
    """Endpoint para crear un nuevo rol."""
    controller = RoleController(db)
    return controller.create_role(role_data)


@router.get(
    "/{role_id}",
    response_model=RoleResponse,
    summary="Obtener rol por ID",
    description="Obtiene la información de un rol específico por su ID"
)
def get_role(
    role_id: int,
    db: Session = Depends(get_db)
):
    """Endpoint para obtener un rol por ID."""
    controller = RoleController(db)
    return controller.get_role(role_id)


@router.get(
    "/",
    response_model=RoleList,
    summary="Listar todos los roles",
    description="Obtiene una lista de todos los roles con paginación"
)
def get_all_roles(
    skip: int = Query(0, ge=0, description="Cantidad de registros a saltar"),
    limit: int = Query(100, ge=1, le=1000, description="Límite de registros a retornar"),
    db: Session = Depends(get_db)
):
    """Endpoint para obtener todos los roles."""
    controller = RoleController(db)
    return controller.get_all_roles(skip=skip, limit=limit)


@router.put(
    "/{role_id}",
    response_model=RoleResponse,
    summary="Actualizar rol",
    description="Actualiza la información de un rol existente"
)
def update_role(
    role_id: int,
    role_data: RoleUpdate,
    db: Session = Depends(get_db)
):
    """Endpoint para actualizar un rol."""
    controller = RoleController(db)
    return controller.update_role(role_id, role_data)


@router.delete(
    "/{role_id}",
    status_code=status.HTTP_200_OK,
    summary="Eliminar rol",
    description="Elimina un rol del sistema"
)
def delete_role(
    role_id: int,
    db: Session = Depends(get_db)
):
    """Endpoint para eliminar un rol."""
    controller = RoleController(db)
    return controller.delete_role(role_id)
