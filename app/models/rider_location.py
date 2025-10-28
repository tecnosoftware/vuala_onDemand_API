"""
Modelos de ubicación de riders.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, BigInteger, Float, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class RiderLastLocation(Base):
    """Modelo de última ubicación del rider (relación 1-1)."""
    
    __tablename__ = "rider_last_locations"
    
    rider_id = Column(Integer, ForeignKey("riders.id", ondelete="CASCADE"), primary_key=True)
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    speed = Column(Float, nullable=True)
    heading = Column(Float, nullable=True)
    accuracy = Column(Float, nullable=True)
    battery = Column(Integer, nullable=True)
    source = Column(String(20), nullable=True)  # ios/android/web
    ts = Column(DateTime, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relaciones
    rider = relationship("Rider", back_populates="last_location")
    
    def __repr__(self):
        return f"<RiderLastLocation(rider_id={self.rider_id}, lat={self.lat}, lng={self.lng})>"


class RiderLocation(Base):
    """Modelo de historial de ubicaciones del rider (relación 1-N)."""
    
    __tablename__ = "rider_locations"
    
    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    rider_id = Column(Integer, ForeignKey("riders.id", ondelete="CASCADE"), nullable=False, index=True)
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    speed = Column(Float, nullable=True)
    heading = Column(Float, nullable=True)
    accuracy = Column(Float, nullable=True)
    ts = Column(DateTime, nullable=False, index=True)
    
    # Relaciones
    rider = relationship("Rider", back_populates="locations")
    
    def __repr__(self):
        return f"<RiderLocation(id={self.id}, rider_id={self.rider_id}, ts={self.ts})>"
