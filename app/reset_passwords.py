"""Script para resetear contraseñas a valores conocidos."""
from sqlalchemy import text
import bcrypt
from app.core.database import db_connection

db = db_connection.get_session()

# Definir contraseñas conocidas
passwords = {
    'admin@vuala.com': 'admin123456',
    'user@vuala.com': 'user123456',
    'rider1@vuala.com': 'rider123456'
}

print("\n🔄 Reseteando contraseñas...\n")

for email, password in passwords.items():
    # Hashear la nueva contraseña con bcrypt
    password_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt).decode('utf-8')
    
    # Actualizar en la base de datos
    result = db.execute(
        text("UPDATE users SET password = :password WHERE email = :email"),
        {"password": hashed, "email": email}
    )
    
    if result.rowcount > 0:
        print(f"✅ {email} -> contraseña actualizada a: {password}")
    else:
        print(f"❌ {email} -> usuario no encontrado")

db.commit()
db.close()

print("\n✅ Contraseñas reseteadas exitosamente!")
print("\n🔑 Credenciales de acceso:")
print("   - admin@vuala.com / admin123456")
print("   - user@vuala.com / user123456")
print("   - rider1@vuala.com / rider123456")
