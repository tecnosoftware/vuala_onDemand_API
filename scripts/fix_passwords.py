"""
Script para verificar y corregir contraseñas en la base de datos.
"""
import sys
from pathlib import Path

# Agregar el directorio raíz al path
sys.path.append(str(Path(__file__).parents[1]))

from app.core.database import db_connection
from app.models.user import User
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def fix_passwords():
    """Verifica y corrige las contraseñas en la base de datos."""
    print("🔧 Verificando contraseñas en la base de datos...")
    
    db = db_connection.get_session()
    
    try:
        users = db.query(User).all()
        print(f"📊 Encontrados {len(users)} usuarios")
        
        for user in users:
            print(f"\n👤 Usuario: {user.username} ({user.email})")
            print(f"   Longitud del hash: {len(user.password)} caracteres")
            
            # Verificar si el hash parece válido (bcrypt hashes empiezan con $2b$)
            if user.password.startswith('$2b$') or user.password.startswith('$2a$') or user.password.startswith('$2y$'):
                print(f"   ✅ Hash válido de bcrypt")
                
                # Intentar verificar con una contraseña de prueba
                try:
                    pwd_context.verify("test", user.password)
                    print(f"   ✅ Hash funcional")
                except Exception as e:
                    print(f"   ⚠️  Advertencia: {e}")
            else:
                print(f"   ❌ Hash NO válido o contraseña en texto plano")
                print(f"   🔄 Rehashing contraseña...")
                
                # Si la contraseña no está hasheada, hashearla
                # NOTA: Esto asume que la contraseña actual es el texto plano
                new_hash = pwd_context.hash(user.password)
                user.password = new_hash
                db.commit()
                print(f"   ✅ Contraseña actualizada")
        
        print("\n✅ Verificación completada")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    fix_passwords()
