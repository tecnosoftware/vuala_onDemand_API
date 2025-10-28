"""
Modelo de órdenes.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Numeric
from sqlalchemy.orm import relationship
from app.core.database import Base


class Order(Base):
    """Modelo de órdenes en la base de datos."""
    
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False, index=True)
    rider_id = Column(Integer, ForeignKey("riders.id", ondelete="SET NULL"), nullable=True, index=True)
    status = Column(String(50), default="pending", nullable=False)
    
    # Delivery details
    pickup_address = Column(Text, nullable=True)
    delivery_address = Column(Text, nullable=True)
    
    # Scheduling
    is_scheduled = Column(Boolean, default=False, nullable=False)
    scheduled_date = Column(DateTime, nullable=True)
    scheduled_time = Column(String(10), nullable=True)
    
    # Route information
    distance_km = Column(Numeric(10, 2), nullable=True)
    estimated_time = Column(String(50), nullable=True)
    estimated_price = Column(Numeric(10, 2), nullable=True)
    total_amount = Column(Numeric(10, 2), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relaciones
    customer = relationship("Customer", back_populates="orders")
    rider = relationship("Rider", back_populates="orders")
    
    def __repr__(self):
        return f"<Order(id={self.id}, customer_id={self.customer_id}, status='{self.status}')>"
