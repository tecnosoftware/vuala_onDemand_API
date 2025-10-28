"""
Rutas de la API para autenticación.
"""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.controllers.auth_controller import AuthController
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    RegisterResponse,
    LoginResponse,
    ErrorResponse
)


router = APIRouter(
    prefix="/auth",
    tags=["authentication"],
    responses={
        400: {"model": ErrorResponse, "description": "Bad Request"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        409: {"model": ErrorResponse, "description": "Conflict"},
        500: {"model": ErrorResponse, "description": "Internal Server Error"}
    }
)


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registro de Usuario",
    description="""
    Crea una nueva cuenta de usuario y su cliente asociado automáticamente.
    
    **Proceso de Registro:**
    1. Valida los datos de entrada
    2. Verifica que el email no exista
    3. Genera un username único basado en el email
    4. Hashea la contraseña con bcrypt (salt: 12)
    5. Crea el usuario con roleId=2 (customer)
    6. Genera un DNI único para el cliente
    7. Crea el registro de cliente asociado
    8. Todo se ejecuta en una transacción atómica
    
    **Validaciones:**
    - Todos los campos son requeridos
    - Email debe tener formato válido
    - Contraseña mínimo 6 caracteres
    - Email no puede estar duplicado
    - El nombre se divide automáticamente en nombre y apellido
    """,
    responses={
        201: {
            "description": "Cuenta creada exitosamente",
            "content": {
                "application/json": {
                    "example": {
                        "message": "Cuenta creada exitosamente.",
                        "user": {
                            "id": 1,
                            "username": "juan123",
                            "name": "Juan",
                            "email": "juan@ejemplo.com",
                            "role_id": 2,
                            "created_at": "2024-01-01T00:00:00.000Z"
                        },
                        "customer": {
                            "id": 1,
                            "name": "Juan",
                            "lastname": "Pérez",
                            "dni": "DNI-1-1704067200000"
                        }
                    }
                }
            }
        },
        400: {
            "description": "Datos inválidos",
            "content": {
                "application/json": {
                    "examples": {
                        "campos_requeridos": {
                            "summary": "Campos requeridos",
                            "value": {"message": "Todos los campos son requeridos."}
                        },
                        "password_corta": {
                            "summary": "Contraseña muy corta",
                            "value": {"message": "La contraseña debe tener al menos 6 caracteres."}
                        },
                        "email_invalido": {
                            "summary": "Email inválido",
                            "value": {"message": "Correo electrónico inválido."}
                        }
                    }
                }
            }
        },
        409: {
            "description": "Email duplicado",
            "content": {
                "application/json": {
                    "example": {
                        "message": "Ya existe una cuenta con este correo electrónico."
                    }
                }
            }
        }
    }
)
def register_user(
    register_data: RegisterRequest,
    db: Session = Depends(get_db)
):
    """
    Endpoint para registrar un nuevo usuario.
    
    Crea automáticamente el usuario y su perfil de cliente asociado.
    """
    controller = AuthController(db)
    return controller.register(register_data)


@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
    summary="Login de Usuario",
    description="""
    Autentica un usuario mediante email y contraseña.
    
    **Proveedores Soportados:**
    - Credentials: Email y contraseña
    
    **Validaciones:**
    - Email y contraseña son requeridos
    - El usuario debe existir en la base de datos
    - La contraseña debe coincidir con el hash almacenado
    
    **Seguridad:**
    - Utiliza bcrypt para comparar contraseñas
    - La sesión se maneja mediante JWT
    - El rol del usuario se incluye en el token
    - La contraseña nunca se devuelve en la respuesta
    """,
    responses={
        200: {
            "description": "Login exitoso",
            "content": {
                "application/json": {
                    "example": {
                        "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                        "token_type": "bearer",
                        "user": {
                            "id": 1,
                            "username": "juan123",
                            "name": "Juan",
                            "email": "juan@ejemplo.com",
                            "role_id": 2,
                            "created_at": "2024-01-01T00:00:00.000Z"
                        },
                        "expires_in": 3600
                    }
                }
            }
        },
        401: {
            "description": "Credenciales inválidas",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Invalid credentials"
                    }
                }
            }
        }
    }
)
def login_user(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    """
    Endpoint para autenticar un usuario.
    
    Genera un token JWT que expira en 1 hora.
    """
    controller = AuthController(db)
    return controller.login(login_data)
