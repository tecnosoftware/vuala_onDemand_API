"""
Rutas de la API para perfil de usuario.

⚠️ Autenticación Requerida: Todos los endpoints requieren sesión activa.
"""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.controllers.profile_controller import ProfileController
from app.schemas.profile import (
    ProfileGetResponse,
    ProfileUpdateRequest,
    ProfileUpdateResponse,
    ChangePasswordRequest,
    ChangePasswordResponse
)
from app.dependencies.auth import require_auth
from app.models.user import User


router = APIRouter(
    prefix="/profile",
    tags=["profile"],
    responses={
        401: {"description": "No autorizado"},
        404: {"description": "No encontrado"}
    }
)


@router.get(
    "/",
    response_model=ProfileGetResponse,
    status_code=status.HTTP_200_OK,
    summary="Obtener Perfil del Usuario",
    description="""
    Obtiene la información del perfil del usuario autenticado actualmente.
    
    **Campos en la Respuesta:**
    - id: ID único del usuario
    - name: Nombre del usuario
    - email: Correo electrónico
    - username: Nombre de usuario único
    - avatar: URL del avatar (puede ser null)
    - createdAt: Fecha de creación de la cuenta
    - updatedAt: Fecha de última actualización
    
    **Nota:** Este endpoint obtiene automáticamente el usuario de la sesión, 
    no requiere pasar el ID.
    
    **Autenticación:** Requerida
    """,
    responses={
        200: {
            "description": "Perfil obtenido exitosamente",
            "content": {
                "application/json": {
                    "example": {
                        "user": {
                            "id": 5,
                            "name": "Juan",
                            "email": "juan@ejemplo.com",
                            "username": "juan123",
                            "avatar": "https://ejemplo.com/avatars/juan.jpg",
                            "createdAt": "2024-01-01T00:00:00.000Z",
                            "updatedAt": "2024-01-15T10:30:00.000Z"
                        }
                    }
                }
            }
        },
        401: {
            "description": "No autenticado",
            "content": {
                "application/json": {
                    "example": {"error": "No autenticado"}
                }
            }
        },
        404: {
            "description": "Usuario no encontrado",
            "content": {
                "application/json": {
                    "example": {"error": "Usuario no encontrado"}
                }
            }
        }
    }
)
def get_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """
    Endpoint para obtener el perfil del usuario autenticado.
    """
    controller = ProfileController(db)
    return controller.get_profile(current_user.id)


@router.patch(
    "/",
    response_model=ProfileUpdateResponse,
    status_code=status.HTTP_200_OK,
    summary="Actualizar Perfil del Usuario",
    description="""
    Actualiza la información del perfil del usuario autenticado.
    
    **Campos Actualizables:**
    - name: Nombre del usuario (opcional)
    - username: Nombre de usuario único (opcional)
    - avatar: URL del avatar (opcional)
    
    **Nota:** Solo se actualizan los campos que se envían en el request. 
    Los campos omitidos mantienen su valor actual.
    
    **Validaciones:**
    - Si se cambia el username, debe ser único en el sistema
    - No se puede actualizar el email mediante este endpoint
    - El usuario debe estar autenticado
    
    **Campos No Modificables:**
    - id: ID del usuario (generado automáticamente)
    - email: Correo electrónico (requiere verificación)
    - roleId: Rol del usuario (solo admin puede cambiar)
    - createdAt: Fecha de creación
    - password: Solo mediante endpoint específico de cambio de contraseña
    
    **Autenticación:** Requerida
    """,
    responses={
        200: {
            "description": "Perfil actualizado exitosamente",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "message": "Perfil actualizado correctamente",
                        "user": {
                            "id": 5,
                            "name": "Juan Carlos",
                            "email": "juan@ejemplo.com",
                            "username": "juancarlos123",
                            "avatar": "https://ejemplo.com/avatars/nuevo-avatar.jpg",
                            "updatedAt": "2024-01-15T11:00:00.000Z"
                        }
                    }
                }
            }
        },
        400: {
            "description": "Error de validación",
            "content": {
                "application/json": {
                    "example": {"error": "El nombre de usuario ya está en uso"}
                }
            }
        },
        401: {
            "description": "No autenticado",
            "content": {
                "application/json": {
                    "example": {"error": "No autenticado"}
                }
            }
        },
        404: {
            "description": "Usuario no encontrado",
            "content": {
                "application/json": {
                    "example": {"error": "Usuario no encontrado"}
                }
            }
        }
    }
)
def update_profile(
    profile_data: ProfileUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """
    Endpoint para actualizar el perfil del usuario autenticado.
    """
    controller = ProfileController(db)
    return controller.update_profile(current_user.id, profile_data)


@router.patch(
    "/password",
    response_model=ChangePasswordResponse,
    status_code=status.HTTP_200_OK,
    summary="Cambiar Contraseña",
    description="""
    Permite al usuario cambiar su contraseña actual por una nueva.
    
    **Campos Requeridos:**
    - currentPassword: Contraseña actual del usuario
    - newPassword: Nueva contraseña deseada
    - confirmPassword: Confirmación de la nueva contraseña
    
    **Validaciones:**
    - Todos los campos son obligatorios
    - newPassword debe tener mínimo 6 caracteres
    - newPassword y confirmPassword deben coincidir
    - currentPassword debe ser correcta
    - El usuario debe tener una contraseña (no aplica para usuarios OAuth)
    
    **Proceso de Cambio de Contraseña:**
    1. Verifica autenticación del usuario
    2. Valida que todos los campos estén presentes
    3. Verifica que las contraseñas nuevas coincidan
    4. Obtiene el usuario de la base de datos con su password hash
    5. Compara la contraseña actual con bcrypt
    6. Hashea la nueva contraseña con bcrypt (salt: 10)
    7. Actualiza el password en la base de datos
    
    **Seguridad:**
    - Las contraseñas se hashean con bcrypt
    - Salt rounds: 10 para nuevas contraseñas
    - Las contraseñas nunca se devuelven en las respuestas
    - La contraseña actual se valida antes de permitir el cambio
    
    **Nota:** Los usuarios autenticados con Google pueden no tener contraseña local.
    El endpoint devolverá error 404 para estos usuarios.
    
    **Autenticación:** Requerida
    """,
    responses={
        200: {
            "description": "Contraseña actualizada exitosamente",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "message": "Contraseña actualizada correctamente"
                    }
                }
            }
        },
        400: {
            "description": "Error de validación",
            "content": {
                "application/json": {
                    "examples": {
                        "campos_requeridos": {
                            "summary": "Campos requeridos",
                            "value": {"error": "Todos los campos son requeridos"}
                        },
                        "no_coinciden": {
                            "summary": "Contraseñas no coinciden",
                            "value": {"error": "Las contraseñas no coinciden"}
                        },
                        "password_corta": {
                            "summary": "Contraseña muy corta",
                            "value": {"error": "La contraseña debe tener al menos 6 caracteres"}
                        },
                        "password_incorrecta": {
                            "summary": "Contraseña actual incorrecta",
                            "value": {"error": "La contraseña actual es incorrecta"}
                        }
                    }
                }
            }
        },
        401: {
            "description": "No autenticado",
            "content": {
                "application/json": {
                    "example": {"error": "No autenticado"}
                }
            }
        },
        404: {
            "description": "Usuario no encontrado o sin contraseña (OAuth)",
            "content": {
                "application/json": {
                    "example": {"error": "Usuario no encontrado"}
                }
            }
        }
    }
)
def change_password(
    password_data: ChangePasswordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """
    Endpoint para cambiar la contraseña del usuario autenticado.
    """
    controller = ProfileController(db)
    return controller.change_password(current_user.id, password_data)
