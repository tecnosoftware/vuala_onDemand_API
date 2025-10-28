"""Script temporal para verificar usuarios."""
from sqlalchemy import text
from app.core.database import db_connection

db = db_connection.get_session()

# Consulta SQL directa
result = db.execute(text("SELECT id, email, username, password FROM users LIMIT 3"))
users = result.fetchall()

print(f"\n📊 Total de usuarios encontrados: {len(users)}\n")

if len(users) == 0:
    print("❌ No hay usuarios en la base de datos")
    print("💡 Necesitas inicializar la base de datos con datos")
else:
    print("🔍 Usuarios en la base de datos:\n")
    for u in users:
        print(f"ID: {u[0]}")
        print(f"Email: {u[1]}")
        print(f"Username: {u[2]}")
        print(f"Hash (primeros 40): {u[3][:40]}...")
        print(f"Longitud: {len(u[3])}")
        is_bcrypt = u[3].startswith('$2')
        print(f"Tipo: {'✅ bcrypt' if is_bcrypt else '❌ OTRO/TEXTO PLANO'}")
        print("-" * 60)

db.close()
