"""
Implementación del patrón Factory para crear diferentes tipos de repositorios.
"""
from abc import ABC, abstractmethod
from typing import Type, TypeVar, Generic, Optional, List
from sqlalchemy.orm import Session
from app.core.database import Base


T = TypeVar('T', bound=Base)


class BaseRepository(ABC, Generic[T]):
    """Repositorio base abstracto."""
    
    def __init__(self, db: Session, model: Type[T]):
        self.db = db
        self.model = model
    
    @abstractmethod
    def create(self, obj_in: dict) -> T:
        """Crea un nuevo registro."""
        pass
    
    @abstractmethod
    def get(self, id: int) -> Optional[T]:
        """Obtiene un registro por ID."""
        pass
    
    @abstractmethod
    def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        """Obtiene todos los registros."""
        pass
    
    @abstractmethod
    def update(self, id: int, obj_in: dict) -> Optional[T]:
        """Actualiza un registro."""
        pass
    
    @abstractmethod
    def delete(self, id: int) -> bool:
        """Elimina un registro."""
        pass


class SQLAlchemyRepository(BaseRepository[T]):
    """Implementación concreta del repositorio usando SQLAlchemy."""
    
    def create(self, obj_in: dict) -> T:
        """Crea un nuevo registro en la base de datos."""
        db_obj = self.model(**obj_in)
        self.db.add(db_obj)
        self.db.commit()
        self.db.refresh(db_obj)
        return db_obj
    
    def get(self, id: int) -> Optional[T]:
        """Obtiene un registro por ID."""
        return self.db.query(self.model).filter(self.model.id == id).first()
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        """Obtiene todos los registros con paginación."""
        return self.db.query(self.model).offset(skip).limit(limit).all()
    
    def update(self, id: int, obj_in: dict) -> Optional[T]:
        """Actualiza un registro existente."""
        db_obj = self.get(id)
        if db_obj:
            for field, value in obj_in.items():
                setattr(db_obj, field, value)
            self.db.commit()
            self.db.refresh(db_obj)
        return db_obj
    
    def delete(self, id: int) -> bool:
        """Elimina un registro por ID."""
        db_obj = self.get(id)
        if db_obj:
            self.db.delete(db_obj)
            self.db.commit()
            return True
        return False


class RepositoryFactory:
    """
    Patrón Factory para crear repositorios.
    Permite crear diferentes tipos de repositorios según sea necesario.
    """
    
    @staticmethod
    def create_repository(
        db: Session,
        model: Type[T],
        repository_type: str = "sqlalchemy"
    ) -> BaseRepository[T]:
        """
        Crea un repositorio según el tipo especificado.
        
        Args:
            db: Sesión de la base de datos
            model: Modelo SQLAlchemy
            repository_type: Tipo de repositorio a crear
            
        Returns:
            Instancia del repositorio
        """
        if repository_type == "sqlalchemy":
            return SQLAlchemyRepository(db=db, model=model)
        else:
            raise ValueError(f"Tipo de repositorio no soportado: {repository_type}")
    
    @staticmethod
    def create_sqlalchemy_repository(db: Session, model: Type[T]) -> SQLAlchemyRepository[T]:
        """Atajo para crear un repositorio SQLAlchemy."""
        return SQLAlchemyRepository(db=db, model=model)
