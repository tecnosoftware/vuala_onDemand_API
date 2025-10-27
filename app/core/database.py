"""
Implementación del patrón Singleton para la conexión a la base de datos.
"""
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from app.config.settings import settings


# Base para los modelos
Base = declarative_base()


class DatabaseConnection:
    """
    Patrón Singleton para gestionar la conexión a la base de datos.
    Asegura que solo exista una instancia de la conexión durante toda la aplicación.
    """
    
    _instance = None
    _engine = None
    _session_local = None
    
    def __new__(cls):
        """Implementación del patrón Singleton."""
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Inicializa la conexión a la base de datos."""
        if self._engine is None:
            self._engine = create_engine(
                settings.database_url,
                pool_pre_ping=True,
                pool_size=10,
                max_overflow=20,
                echo=settings.debug
            )
            
            self._session_local = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self._engine
            )
    
    @property
    def engine(self):
        """Retorna el engine de SQLAlchemy."""
        return self._engine
    
    @property
    def session_local(self):
        """Retorna el sessionmaker."""
        return self._session_local
    
    def get_session(self) -> Session:
        """Crea y retorna una nueva sesión."""
        return self._session_local()
    
    def create_all_tables(self):
        """Crea todas las tablas en la base de datos."""
        Base.metadata.create_all(bind=self._engine)
    
    def drop_all_tables(self):
        """Elimina todas las tablas de la base de datos."""
        Base.metadata.drop_all(bind=self._engine)


# Instancia global del Singleton
db_connection = DatabaseConnection()


def get_db() -> Generator[Session, None, None]:
    """
    Dependency para obtener una sesión de base de datos.
    Se usa en las rutas de FastAPI con Depends().
    """
    db = db_connection.get_session()
    try:
        yield db
    finally:
        db.close()
