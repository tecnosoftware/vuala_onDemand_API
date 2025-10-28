"""Script para verificar un usuario específico y probar su contraseña."""
from sqlalchemy import text
import bcrypt
from passlib.context import CryptContext
from app.core.database import db_connection

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

db = db_connection.get_session()

# Usuario a verificar
email = "jbarretodev6105@gmail.com"
password_to_test = "qwertyui"

print(f"\n🔍 Verificando usuario: {email}\n")

# Buscar usuario
result = db.execute(
    text("SELECT id, email, username, password FROM users WHERE email = :email"),
    {"email": email}
)
user = result.fetchone()

if not user:
    print(f"❌ Usuario no encontrado en la base de datos")
else:
    print(f"✅ Usuario encontrado:")
    print(f"   ID: {user[0]}")
    print(f"   Email: {user[1]}")
    print(f"   Username: {user[2]}")
    print(f"   Hash: {user[3][:50]}...")
    print(f"   Longitud hash: {len(user[3])}")
    
    stored_hash = user[3]
    
    # Verificar tipo de hash
    if stored_hash.startswith('$2b$') or stored_hash.startswith('$2a$') or stored_hash.startswith('$2y$'):
        print(f"   Tipo: ✅ bcrypt")
    else:
        print(f"   Tipo: ❌ NO es bcrypt estándar")
    
    print(f"\n🔐 Probando contraseña: '{password_to_test}'")
    
    # Método 1: bcrypt directo
    try:
        password_bytes = password_to_test.encode('utf-8')
        hash_bytes = stored_hash.encode('utf-8')
        result_bcrypt = bcrypt.checkpw(password_bytes, hash_bytes)
        print(f"   bcrypt directo: {'✅ CORRECTO' if result_bcrypt else '❌ INCORRECTO'}")
    except Exception as e:
        print(f"   bcrypt directo: ❌ Error - {e}")
    
    # Método 2: passlib
    try:
        result_passlib = pwd_context.verify(password_to_test, stored_hash)
        print(f"   passlib: {'✅ CORRECTO' if result_passlib else '❌ INCORRECTO'}")
    except Exception as e:
        print(f"   passlib: ❌ Error - {e}")

db.close()
