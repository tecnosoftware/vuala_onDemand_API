"""
Modelo de riders/conductores.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Numeric, Enum
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.enums import RiderStatus


class Rider(Base):
    """Modelo de riders/conductores en la base de datos."""
    
    __tablename__ = "riders"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    status = Column(Enum(RiderStatus), default=RiderStatus.OFFLINE, nullable=False, index=True)
    phone = Column(String(20), nullable=False)
    license_number = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    rating = Column(Numeric(3, 2), nullable=True)  # 0.00 - 5.00
    completed_orders = Column(Integer, default=0, nullable=False)  # Mantener para compatibilidad
    total_deliveries = Column(Integer, default=0, nullable=False)  # Alias para completed_orders
    current_lat = Column(Numeric(10, 8), nullable=True)  # Latitud actual
    current_lng = Column(Numeric(11, 8), nullable=True)  # Longitud actual
    last_location_update = Column(DateTime, nullable=True)  # Última actualización de ubicación
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relaciones
    user = relationship("User", back_populates="riders")
    vehicle = relationship("Vehicle", back_populates="rider", uselist=False, cascade="all, delete-orphan")
    last_location = relationship("RiderLastLocation", back_populates="rider", uselist=False, cascade="all, delete-orphan")
    locations = relationship("RiderLocation", back_populates="rider", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="rider")
    
    def __repr__(self):
        return f"<Rider(id={self.id}, user_id={self.user_id}, status='{self.status}')>"
