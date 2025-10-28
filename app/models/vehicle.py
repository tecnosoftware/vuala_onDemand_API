"""
Modelo de vehículos.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.enums import VehicleType


class Vehicle(Base):
    """Modelo de vehículos en la base de datos."""
    
    __tablename__ = "vehicles"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    rider_id = Column(Integer, ForeignKey("riders.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    type = Column(Enum(VehicleType), nullable=False)
    brand = Column(String(100), nullable=True)
    model = Column(String(100), nullable=True)
    year = Column(Integer, nullable=True)
    license_plate = Column(String(20), unique=True, nullable=False)
    color = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relaciones
    rider = relationship("Rider", back_populates="vehicle")
    
    def __repr__(self):
        return f"<Vehicle(id={self.id}, type='{self.type}', license_plate='{self.license_plate}')>"
