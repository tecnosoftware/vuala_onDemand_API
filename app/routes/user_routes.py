"""
Rutas de la API para usuarios (Admin).

🔒 Permisos: Solo usuarios con rol "admin" pueden acceder.
⚠️ Autenticación Requerida: Todos los endpoints requieren sesión activa.
"""
from typing import Optional
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.controllers.user_controller import UserController
from app.schemas.user import UserListResponse
from app.dependencies.auth import require_admin
from app.models.user import User


router = APIRouter(
    prefix="/users",
    tags=["users"],
    responses={
        401: {"description": "No autorizado"},
        403: {"description": "Sin permisos"},
        404: {"description": "No encontrado"}
    }
)


@router.get(
    "/",
    response_model=UserListResponse,
    status_code=status.HTTP_200_OK,
    summary="Listar Usuarios",
    description="""
    Obtiene un listado de todos los usuarios del sistema con paginación y filtros opcionales.
    
    🔒 **Restricción:** Solo accesible para usuarios con rol "admin".
    
    **Query Parameters:**
    - page: Número de página (default: 1)
    - limit: Usuarios por página (default: 50)
    - roleId: Filtrar por ID de rol
    
    **Roles Disponibles:**
    - 1: admin - Administrador del sistema
    - 2: customer - Cliente del servicio
    - 3: rider - Repartidor
    - 4: dispatcher - Despachador
    
    **Campos en la Respuesta:**
    - id: ID único del usuario
    - username: Nombre de usuario único
    - name: Nombre del usuario
    - email: Correo electrónico
    - roleId: ID del rol asignado
    - avatar: URL del avatar (puede ser null)
    - createdAt: Fecha de creación de la cuenta
    - role: Objeto con información del rol (id, name)
    
    **Nota:** La contraseña nunca se incluye en las respuestas por seguridad.
    
    **Ordenamiento:** Los usuarios se ordenan por fecha de creación descendente (más recientes primero).
    
    **Autenticación:** Requerida con rol admin
    """,
    responses={
        200: {
            "description": "Lista de usuarios",
            "content": {
                "application/json": {
                    "example": {
                        "users": [
                            {
                                "id": 1,
                                "username": "admin",
                                "name": "Administrador",
                                "email": "admin@ejemplo.com",
                                "roleId": 1,
                                "avatar": None,
                                "createdAt": "2024-01-01T00:00:00.000Z",
                                "role": {
                                    "id": 1,
                                    "name": "admin"
                                }
                            }
                        ],
                        "total": 150,
                        "pages": 3,
                        "currentPage": 1
                    }
                }
            }
        },
        401: {
            "description": "No autorizado",
            "content": {
                "application/json": {
                    "example": {"error": "No autorizado"}
                }
            }
        },
        403: {
            "description": "Sin permisos",
            "content": {
                "application/json": {
                    "example": {"error": "No tienes permisos para listar usuarios"}
                }
            }
        }
    }
)
def get_users(
    page: int = Query(1, ge=1, description="Número de página"),
    limit: int = Query(50, ge=1, le=100, description="Usuarios por página"),
    roleId: Optional[int] = Query(None, description="Filtrar por ID de rol"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Endpoint para listar usuarios (solo admin).
    """
    controller = UserController(db)
    return controller.get_users(
        page=page,
        limit=limit,
        role_id=roleId
    )
