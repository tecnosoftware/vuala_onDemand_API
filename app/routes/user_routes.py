"""
Rutas de la API para usuarios.
"""
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.controllers.user_controller import UserController
from app.schemas.user import UserCreate, UserUpdate, UserResponse, UserList


router = APIRouter(
    prefix="/users",
    tags=["users"],
    responses={404: {"description": "No encontrado"}}
)


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear nuevo usuario",
    description="Crea un nuevo usuario en el sistema"
)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """Endpoint para crear un nuevo usuario."""
    controller = UserController(db)
    return controller.create_user(user_data)


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Obtener usuario por ID",
    description="Obtiene la información de un usuario específico por su ID"
)
def get_user(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Endpoint para obtener un usuario por ID."""
    controller = UserController(db)
    return controller.get_user(user_id)


@router.get(
    "/",
    response_model=UserList,
    summary="Listar todos los usuarios",
    description="Obtiene una lista de todos los usuarios con paginación"
)
def get_all_users(
    skip: int = Query(0, ge=0, description="Cantidad de registros a saltar"),
    limit: int = Query(100, ge=1, le=1000, description="Límite de registros a retornar"),
    db: Session = Depends(get_db)
):
    """Endpoint para obtener todos los usuarios."""
    controller = UserController(db)
    return controller.get_all_users(skip=skip, limit=limit)


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Actualizar usuario",
    description="Actualiza la información de un usuario existente"
)
def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db)
):
    """Endpoint para actualizar un usuario."""
    controller = UserController(db)
    return controller.update_user(user_id, user_data)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_200_OK,
    summary="Eliminar usuario",
    description="Elimina un usuario del sistema"
)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Endpoint para eliminar un usuario."""
    controller = UserController(db)
    return controller.delete_user(user_id)
