"""
Funciones auxiliares para autenticación.
"""
import re
import random
import string
from datetime import datetime
from typing import Tuple
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.customer import Customer


def split_full_name(full_name: str) -> Tuple[str, str]:
    """
    Divide el nombre completo en nombre y apellido.
    
    - Si solo hay 1 palabra: usa la misma para ambos
    - Si hay 2 palabras: primera es nombre, segunda es apellido
    - Si hay 3+ palabras: primera es nombre, resto es apellido
    
    Args:
        full_name: Nombre completo del usuario
        
    Returns:
        Tupla (nombre, apellido)
    """
    parts = full_name.strip().split()
    
    if len(parts) == 0:
        return ("Usuario", "Usuario")
    elif len(parts) == 1:
        return (parts[0], parts[0])
    elif len(parts) == 2:
        return (parts[0], parts[1])
    else:
        # Primera palabra es nombre, resto es apellido
        name = parts[0]
        lastname = " ".join(parts[1:])
        return (name, lastname)


def generate_username(email: str, db: Session) -> str:
    """
    Genera un username único basado en el email.
    
    - Extrae el prefijo del email
    - Elimina caracteres especiales
    - Verifica unicidad en la base de datos
    - Añade contador si el username ya existe
    
    Args:
        email: Email del usuario
        db: Sesión de base de datos
        
    Returns:
        Username único
    """
    # Extraer el prefijo del email (antes del @)
    prefix = email.split("@")[0]
    
    # Eliminar caracteres especiales, dejar solo letras y números
    base_username = re.sub(r'[^a-zA-Z0-9]', '', prefix).lower()
    
    # Si quedó vacío, usar 'user'
    if not base_username:
        base_username = "user"
    
    # Verificar unicidad
    username = base_username
    counter = 1
    
    while db.query(User).filter(User.username == username).first():
        username = f"{base_username}{counter}"
        counter += 1
    
    return username


def generate_unique_dni(user_id: int, db: Session) -> str:
    """
    Genera un DNI único para el cliente.
    
    Formato: DNI-{userId}-{timestamp}
    - Verifica unicidad
    - Añade caracteres aleatorios si es necesario
    
    Args:
        user_id: ID del usuario
        db: Sesión de base de datos
        
    Returns:
        DNI único
    """
    timestamp = int(datetime.utcnow().timestamp() * 1000)  # Milisegundos
    base_dni = f"DNI-{user_id}-{timestamp}"
    
    # Verificar unicidad
    dni = base_dni
    
    while db.query(Customer).filter(Customer.dni == dni).first():
        # Añadir caracteres aleatorios si ya existe
        random_suffix = ''.join(random.choices(string.digits, k=4))
        dni = f"{base_dni}-{random_suffix}"
    
    return dni


def get_customer_role_id(db: Session) -> int:
    """
    Obtiene el ID del rol 'customer'.
    
    Args:
        db: Sesión de base de datos
        
    Returns:
        ID del rol customer (por defecto 2)
    """
    from app.models.role import Role
    
    customer_role = db.query(Role).filter(Role.name == "customer").first()
    if customer_role:
        return customer_role.id
    
    # Si no existe, retornar 2 como valor por defecto según las especificaciones
    return 2
