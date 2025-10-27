"""
Script para inicializar la base de datos con datos de ejemplo.
"""
import sys
from pathlib import Path

# Agregar el directorio raíz al path
sys.path.append(str(Path(__file__).parents[1]))

from app.core.database import db_connection
from app.models.user import User
from app.services.user_service import UserService
from app.schemas.user import UserCreate


def init_db():
    """Inicializa la base de datos con datos de ejemplo."""
    print("🔧 Inicializando base de datos...")
    
    # Crear tablas
    db_connection.create_all_tables()
    print("✅ Tablas creadas")
    
    # Crear una sesión
    db = db_connection.get_session()
    service = UserService(db)
    
    try:
        # Verificar si ya existen usuarios
        users = service.get_all_users()
        if users:
            print(f"⚠️  Ya existen {len(users)} usuario(s) en la base de datos")
            return
        
        # Crear usuario de ejemplo
        user_data = UserCreate(
            email="admin@example.com",
            username="admin",
            full_name="Administrador",
            password="admin123456"
        )
        
        user = service.create_user(user_data)
        print(f"✅ Usuario creado: {user.username} ({user.email})")
        
        # Crear otro usuario de ejemplo
        user_data2 = UserCreate(
            email="user@example.com",
            username="user",
            full_name="Usuario Demo",
            password="user123456"
        )
        
        user2 = service.create_user(user_data2)
        print(f"✅ Usuario creado: {user2.username} ({user2.email})")
        
        print("🎉 Base de datos inicializada correctamente")
        
    except Exception as e:
        print(f"❌ Error al inicializar base de datos: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
