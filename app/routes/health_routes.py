"""
Rutas para health checks y status de la API.
"""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.core.database import get_db
from app.config.settings import settings


router = APIRouter(
    prefix="/health",
    tags=["health"],
)


@router.get(
    "/",
    status_code=status.HTTP_200_OK,
    summary="Health Check",
    description="Verifica que la API esté funcionando correctamente"
)
def health_check():
    """Endpoint básico de health check."""
    return {
        "status": "healthy",
        "app_name": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment
    }


@router.get(
    "/db",
    status_code=status.HTTP_200_OK,
    summary="Database Health Check",
    description="Verifica la conexión a la base de datos"
)
def database_health_check(db: Session = Depends(get_db)):
    """Endpoint para verificar la conexión a la base de datos."""
    try:
        # Ejecutar una consulta simple para verificar la conexión
        db.execute(text("SELECT 1"))
        return {
            "status": "healthy",
            "database": "connected",
            "message": "Conexión a la base de datos exitosa"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "message": f"Error al conectar a la base de datos: {str(e)}"
        }
