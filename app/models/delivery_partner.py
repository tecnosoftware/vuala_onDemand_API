"""
Modelo de socios de entrega.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime
from app.core.database import Base


class DeliveryPartner(Base):
    """Modelo de socios de entrega en la base de datos."""
    
    __tablename__ = "delivery_partners"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    phone = Column(String(20), nullable=True)
    status = Column(String(50), default="active", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<DeliveryPartner(id={self.id}, name='{self.name}', email='{self.email}')>"
