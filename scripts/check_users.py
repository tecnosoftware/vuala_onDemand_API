"""
Script para verificar usuarios y sus contraseñas en la base de datos.
"""
import sys
from pathlib import Path

# Agregar el directorio raíz al path
sys.path.append(str(Path(__file__).parents[1]))

from app.core.database import db_connection
from app.models.user import User
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def check_users():
    """Verifica los usuarios en la base de datos."""
    print("🔍 Verificando usuarios en la base de datos...\n")
    
    db = db_connection.get_session()
    
    try:
        users = db.query(User).limit(5).all()
        
        if not users:
            print("❌ No hay usuarios en la base de datos")
            print("\n💡 Ejecuta: docker exec -it vuala_api python scripts/init_db_complete.py")
            return
        
        print(f"📊 Encontrados {len(users)} usuarios:\n")
        
        for user in users:
            print(f"{'='*60}")
            print(f"👤 ID: {user.id}")
            print(f"📧 Email: {user.email}")
            print(f"👨 Username: {user.username}")
            print(f"🔑 Hash (primeros 30 chars): {user.password[:30]}...")
            print(f"📏 Longitud del hash: {len(user.password)} caracteres")
            
            # Verificar si es un hash de bcrypt válido
            if user.password.startswith('$2b$') or user.password.startswith('$2a$') or user.password.startswith('$2y$'):
                print(f"✅ Hash de bcrypt válido")
            else:
                print(f"❌ NO es un hash de bcrypt (puede ser texto plano u otro algoritmo)")
            
            print()
        
        print(f"{'='*60}\n")
        print("💡 Credenciales de prueba (si usaste init_db_complete.py):")
        print("   - Email: admin@vuala.com / Password: admin123456")
        print("   - Email: john@example.com / Password: customer123")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    check_users()
