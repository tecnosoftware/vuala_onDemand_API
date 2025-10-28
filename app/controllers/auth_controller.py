"""
Controlador para manejar las peticiones HTTP relacionadas con autenticación.
"""
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    RegisterResponse,
    LoginResponse,
    UserResponse,
    CustomerResponse
)
from app.services.auth_service import AuthService
from app.utils.jwt_handler import create_user_token, ACCESS_TOKEN_EXPIRE_MINUTES


class AuthController:
    """Controlador para operaciones de autenticación."""
    
    def __init__(self, db: Session):
        self.service = AuthService(db)
    
    def register(self, register_data: RegisterRequest) -> RegisterResponse:
        """
        Registra un nuevo usuario y su cliente asociado.
        
        Args:
            register_data: Datos de registro
            
        Returns:
            Respuesta con usuario y cliente creados
            
        Raises:
            HTTPException: Si hay errores de validación o el email ya existe
        """
        try:
            # Crear usuario y cliente
            user, customer = self.service.register_user(register_data)
            
            # Construir respuesta
            user_response = UserResponse(
                id=user.id,
                username=user.username,
                name=user.name,
                email=user.email,
                role_id=user.role_id,
                created_at=user.created_at
            )
            
            customer_response = CustomerResponse(
                id=customer.id,
                name=customer.name,
                lastname=customer.lastname,
                dni=customer.dni
            )
            
            return RegisterResponse(
                message="Cuenta creada exitosamente.",
                user=user_response,
                customer=customer_response
            )
            
        except ValueError as e:
            error_message = str(e)
            
            # Determinar código de estado según el error
            if "Ya existe una cuenta" in error_message:
                status_code = status.HTTP_409_CONFLICT
            else:
                status_code = status.HTTP_400_BAD_REQUEST
            
            raise HTTPException(
                status_code=status_code,
                detail=error_message
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error interno del servidor."
            )
    
    def login(self, login_data: LoginRequest) -> LoginResponse:
        """
        Autentica un usuario y genera un token JWT.
        
        Args:
            login_data: Credenciales de login
            
        Returns:
            Respuesta con token y datos del usuario
            
        Raises:
            HTTPException: Si las credenciales son inválidas
        """
        # Autenticar usuario
        user = self.service.authenticate_user(login_data)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
                headers={"WWW-Authenticate": "Bearer"}
            )
        
        # Generar token JWT
        access_token = create_user_token(
            user_id=user.id,
            email=user.email,
            role_id=user.role_id,
            username=user.username
        )
        
        # Construir respuesta
        user_response = UserResponse(
            id=user.id,
            username=user.username,
            name=user.name,
            email=user.email,
            role_id=user.role_id,
            created_at=user.created_at
        )
        
        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            user=user_response,
            expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60  # Convertir a segundos
        )
    
    def get_current_user(self, user_id: int) -> UserResponse:
        """
        Obtiene los datos del usuario actual.
        
        Args:
            user_id: ID del usuario
            
        Returns:
            Datos del usuario
            
        Raises:
            HTTPException: Si el usuario no existe
        """
        user = self.service.get_user_by_id(user_id)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuario no encontrado"
            )
        
        return UserResponse(
            id=user.id,
            username=user.username,
            name=user.name,
            email=user.email,
            role_id=user.role_id,
            created_at=user.created_at
        )
