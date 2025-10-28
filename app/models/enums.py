"""
Enumeraciones para los modelos.
"""
import enum


class RiderStatus(str, enum.Enum):
    """Estado del rider/conductor."""
    OFFLINE = "OFFLINE"
    IDLE = "IDLE"
    ON_DELIVERY = "ON_DELIVERY"


class VehicleType(str, enum.Enum):
    """Tipo de vehículo."""
    MOTORCYCLE = "MOTORCYCLE"
    CAR = "CAR"
    BICYCLE = "BICYCLE"
    SCOOTER = "SCOOTER"


class OrderStatus(str, enum.Enum):
    """Estado de la orden."""
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
