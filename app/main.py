"""
Aplicación principal de FastAPI.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config.settings import settings
from app.core.database import db_connection, Base
from app.routes import (
    user_routes,
    health_routes,
    role_routes,
    customer_routes,
    rider_routes,
    order_routes,
    vehicle_routes,
    rider_location_routes,
    delivery_partner_routes,
    auth_routes,
    profile_routes
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manejador del ciclo de vida de la aplicación.
    Se ejecuta al iniciar y cerrar la aplicación.
    """
    # Startup: Crear tablas si no existen
    print("🚀 Iniciando aplicación...")
    print(f"📊 Conectando a la base de datos: {settings.db_host}:{settings.db_port}/{settings.db_name}")
    
    try:
        # Crear todas las tablas
        Base.metadata.create_all(bind=db_connection.engine)
        print("✅ Tablas de base de datos creadas/verificadas")
    except Exception as e:
        print(f"❌ Error al crear tablas: {e}")
    
    yield
    
    # Shutdown
    print("👋 Cerrando aplicación...")


# Crear instancia de FastAPI
app = FastAPI(
    title=settings.app_name,
    description="API REST desarrollada con FastAPI, PostgreSQL y mejores prácticas",
    version=settings.app_version,
    debug=settings.debug,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar routers
app.include_router(health_routes.router, prefix="/api")  # Health con prefix /api
app.include_router(auth_routes.router, prefix="/api")  # Auth routes sin /v1
app.include_router(profile_routes.router, prefix="/api")  # Profile routes sin /v1
app.include_router(role_routes.router, prefix="/api/v1")
app.include_router(user_routes.router, prefix="/api/v1")
app.include_router(customer_routes.router, prefix="/api/v1")
app.include_router(rider_routes.router, prefix="/api/v1")
app.include_router(order_routes.router, prefix="/api/v1")
app.include_router(vehicle_routes.router, prefix="/api/v1")
app.include_router(rider_location_routes.router, prefix="/api/v1")
app.include_router(delivery_partner_routes.router, prefix="/api/v1")


@app.get("/", tags=["root"])
def read_root():
    """Endpoint raíz de la API."""
    return {
        "message": "Bienvenido a la API",
        "app_name": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "redoc": "/redoc"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
