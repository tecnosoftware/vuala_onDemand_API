"""
Script para inicializar la base de datos con datos de ejemplo completos.
"""
import sys
from pathlib import Path
from datetime import datetime, date

# Agregar el directorio raíz al path
sys.path.append(str(Path(__file__).parents[1]))

from app.core.database import db_connection
from app.models.role import Role
from app.models.user import User
from app.models.customer import Customer
from app.models.rider import Rider
from app.models.order import Order
from app.models.vehicle import Vehicle
from app.models.delivery_partner import DeliveryPartner
from app.models.enums import RiderStatus, VehicleType
from passlib.context import CryptContext


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def init_db():
    """Inicializa la base de datos con datos de ejemplo."""
    print("🔧 Inicializando base de datos completa...")
    
    # Crear tablas
    db_connection.create_all_tables()
    print("✅ Tablas creadas")
    
    # Crear una sesión
    db = db_connection.get_session()
    
    try:
        # Verificar si ya existen roles
        existing_roles = db.query(Role).count()
        if existing_roles > 0:
            print(f"⚠️  Ya existen {existing_roles} rol(es) en la base de datos")
            return
        
        # 1. Crear roles
        print("\n📋 Creando roles...")
        roles = [
            Role(name="admin", description="Administrador del sistema"),
            Role(name="customer", description="Cliente del sistema"),
            Role(name="rider", description="Conductor/Rider"),
            Role(name="partner", description="Socio de entrega"),
        ]
        db.add_all(roles)
        db.commit()
        print(f"✅ {len(roles)} roles creados")
        
        # 2. Crear usuarios
        print("\n👥 Creando usuarios...")
        admin_role = db.query(Role).filter(Role.name == "admin").first()
        customer_role = db.query(Role).filter(Role.name == "customer").first()
        rider_role = db.query(Role).filter(Role.name == "rider").first()
        
        users = [
            User(
                username="admin",
                name="Administrador",
                email="admin@vuala.com",
                password=pwd_context.hash("admin123456"),
                role_id=admin_role.id
            ),
            User(
                username="johndoe",
                name="John Doe",
                email="john@example.com",
                password=pwd_context.hash("customer123"),
                role_id=customer_role.id
            ),
            User(
                username="janesmith",
                name="Jane Smith",
                email="jane@example.com",
                password=pwd_context.hash("customer123"),
                role_id=customer_role.id
            ),
            User(
                username="ridercarlos",
                name="Carlos Ramirez",
                email="carlos@riders.com",
                password=pwd_context.hash("rider123"),
                role_id=rider_role.id
            ),
            User(
                username="ridermaria",
                name="Maria Rodriguez",
                email="maria@riders.com",
                password=pwd_context.hash("rider123"),
                role_id=rider_role.id
            ),
        ]
        db.add_all(users)
        db.commit()
        print(f"✅ {len(users)} usuarios creados")
        
        # 3. Crear clientes
        print("\n🛍️ Creando clientes...")
        john = db.query(User).filter(User.username == "johndoe").first()
        jane = db.query(User).filter(User.username == "janesmith").first()
        
        customers = [
            Customer(
                name="John",
                lastname="Doe",
                address="Av. Principal 123, Ciudad",
                dni="12345678",
                date_of_birth=date(1990, 5, 15),
                user_id=john.id
            ),
            Customer(
                name="Jane",
                lastname="Smith",
                address="Calle Secundaria 456, Ciudad",
                dni="87654321",
                date_of_birth=date(1992, 8, 20),
                user_id=jane.id
            ),
        ]
        db.add_all(customers)
        db.commit()
        print(f"✅ {len(customers)} clientes creados")
        
        # 4. Crear riders
        print("\n🏍️ Creando riders...")
        carlos = db.query(User).filter(User.username == "ridercarlos").first()
        maria = db.query(User).filter(User.username == "ridermaria").first()
        
        riders = [
            Rider(
                user_id=carlos.id,
                status=RiderStatus.IDLE,
                phone="+1234567890",
                license_number="LIC123456",
                is_active=True,
                rating=4.8,
                completed_orders=120
            ),
            Rider(
                user_id=maria.id,
                status=RiderStatus.IDLE,
                phone="+0987654321",
                license_number="LIC654321",
                is_active=True,
                rating=4.9,
                completed_orders=150
            ),
        ]
        db.add_all(riders)
        db.commit()
        print(f"✅ {len(riders)} riders creados")
        
        # 5. Crear vehículos
        print("\n🚗 Creando vehículos...")
        carlos_rider = db.query(Rider).filter(Rider.user_id == carlos.id).first()
        maria_rider = db.query(Rider).filter(Rider.user_id == maria.id).first()
        
        vehicles = [
            Vehicle(
                rider_id=carlos_rider.id,
                type=VehicleType.MOTORCYCLE,
                brand="Honda",
                model="CBR 150",
                year=2022,
                license_plate="ABC-123",
                color="Rojo"
            ),
            Vehicle(
                rider_id=maria_rider.id,
                type=VehicleType.CAR,
                brand="Toyota",
                model="Corolla",
                year=2021,
                license_plate="XYZ-789",
                color="Blanco"
            ),
        ]
        db.add_all(vehicles)
        db.commit()
        print(f"✅ {len(vehicles)} vehículos creados")
        
        # 6. Crear órdenes
        print("\n📦 Creando órdenes...")
        john_customer = db.query(Customer).filter(Customer.user_id == john.id).first()
        jane_customer = db.query(Customer).filter(Customer.user_id == jane.id).first()
        
        orders = [
            Order(
                customer_id=john_customer.id,
                rider_id=carlos_rider.id,
                status="assigned",
                pickup_address="Centro Comercial Plaza, Local 10",
                delivery_address="Av. Principal 123, Ciudad",
                distance_km=5.2,
                estimated_time="15 minutos",
                estimated_price=8.50,
                total_amount=8.50
            ),
            Order(
                customer_id=jane_customer.id,
                status="pending",
                pickup_address="Restaurante El Sabor, Calle 5",
                delivery_address="Calle Secundaria 456, Ciudad",
                distance_km=3.8,
                estimated_time="12 minutos",
                estimated_price=6.00,
                total_amount=6.00
            ),
        ]
        db.add_all(orders)
        db.commit()
        print(f"✅ {len(orders)} órdenes creadas")
        
        # 7. Crear socios de entrega
        print("\n🤝 Creando socios de entrega...")
        partners = [
            DeliveryPartner(
                name="Fast Delivery Inc",
                email="contact@fastdelivery.com",
                phone="+1555123456",
                status="active"
            ),
            DeliveryPartner(
                name="Express Logistics",
                email="info@expresslog.com",
                phone="+1555789012",
                status="active"
            ),
        ]
        db.add_all(partners)
        db.commit()
        print(f"✅ {len(partners)} socios creados")
        
        print("\n🎉 Base de datos inicializada correctamente")
        print("\n📊 Resumen:")
        print(f"   - {len(roles)} roles")
        print(f"   - {len(users)} usuarios")
        print(f"   - {len(customers)} clientes")
        print(f"   - {len(riders)} riders")
        print(f"   - {len(vehicles)} vehículos")
        print(f"   - {len(orders)} órdenes")
        print(f"   - {len(partners)} socios de entrega")
        
        print("\n🔑 Credenciales de acceso:")
        print("   Admin: admin / admin123456")
        print("   Cliente 1: johndoe / customer123")
        print("   Cliente 2: janesmith / customer123")
        print("   Rider 1: ridercarlos / rider123")
        print("   Rider 2: ridermaria / rider123")
        
    except Exception as e:
        print(f"❌ Error al inicializar base de datos: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
