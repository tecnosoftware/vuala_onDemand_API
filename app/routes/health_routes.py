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
    description="Verifica que la API esté funcionando correctamente. Usado para monitoreo y balanceadores de carga."
)
def health_check():
    """
    Endpoint básico de health check.
    
    Usos comunes:
    - Monitoreo de aplicación (Prometheus, Datadog, New Relic)
    - Balanceadores de carga (AWS ELB, Nginx, HAProxy)
    - Kubernetes liveness/readiness probes
    - CI/CD para verificar deployment exitoso
    - Monitoring scripts y alertas
    """
    return {
        "status": "ok",
        "message": "API is running",
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment
    }


@router.get(
    "/db",
    status_code=status.HTTP_200_OK,
    summary="Database Health Check",
    description="Verifica la conexión a la base de datos. Usado para readiness probes y monitoreo de dependencias."
)
def database_health_check(db: Session = Depends(get_db)):
    """
    Endpoint para verificar la conexión a la base de datos.
    
    Usos comunes:
    - Kubernetes readiness probe (no recibir tráfico si DB está caída)
    - Monitoreo de dependencias críticas
    - Health checks compuestos (API + DB)
    - Alertas de infraestructura
    """
    try:
        # Ejecutar una consulta simple para verificar la conexión
        db.execute(text("SELECT 1"))
        return {
            "status": "ok",
            "database": "connected",
            "message": "Database connection successful"
        }
    except Exception as e:
        return {
            "status": "error",
            "database": "disconnected",
            "message": f"Database connection failed: {str(e)}"
        }
