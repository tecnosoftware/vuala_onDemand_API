"""
Dependencias de autenticación para FastAPI.
"""
from typing import Optional
from fastapi import Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.utils.jwt_handler import decode_access_token


async def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> User:
    """
    Obtiene el usuario actual desde el token JWT.
    
    Args:
        authorization: Header de autorización con el token Bearer
        db: Sesión de base de datos
        
    Returns:
        Usuario autenticado
        
    Raises:
        HTTPException: Si no está autenticado o el token es inválido
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "No autorizado"},
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    # Extraer token del header "Bearer <token>"
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"error": "No autorizado"},
                headers={"WWW-Authenticate": "Bearer"}
            )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "No autorizado"},
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    # Decodificar token
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "No autorizado"},
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    # Obtener usuario
    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "No autorizado"},
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "No autorizado"},
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    return user


# Alias para compatibilidad
require_auth = get_current_user


async def require_admin(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> User:
    """
    Verifica que el usuario autenticado sea administrador.
    
    Args:
        current_user: Usuario autenticado
        db: Sesión de base de datos
        
    Returns:
        Usuario si es admin
        
    Raises:
        HTTPException: Si el usuario no es admin
    """
    from app.models.role import Role
    
    # Obtener el rol del usuario
    role = db.query(Role).filter(Role.id == current_user.role_id).first()
    
    if not role or role.name != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"error": "No tienes permisos para realizar esta acción"}
        )
    
    return current_user


async def require_rider(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> User:
    """
    Verifica que el usuario autenticado sea un rider.
    
    Args:
        current_user: Usuario autenticado
        db: Sesión de base de datos
        
    Returns:
        Usuario si es rider
        
    Raises:
        HTTPException: Si el usuario no es rider
    """
    from app.models.rider import Rider
    
    # Verificar si el usuario tiene perfil de rider
    rider = db.query(Rider).filter(Rider.user_id == current_user.id).first()
    
    if not rider:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"error": "Usuario no es un repartidor"}
        )
    
    return current_user
