"""
Capa de servicio para la lógica de negocio de autenticación.
"""
from typing import Optional, Tuple
from sqlalchemy.orm import Session
import bcrypt
from app.models.user import User
from app.models.customer import Customer
from app.schemas.auth import RegisterRequest, LoginRequest
from app.utils.auth_helpers import (
    split_full_name,
    generate_username,
    generate_unique_dni,
    get_customer_role_id
)


class AuthService:
    """Servicio para manejar la lógica de autenticación."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def _hash_password(self, password: str) -> str:
        """
        Hashea una contraseña usando bcrypt con salt 12.
        
        Args:
            password: Contraseña en texto plano
            
        Returns:
            Contraseña hasheada
        """
        password_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt(rounds=12)
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode('utf-8')
    
    def _verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Verifica si una contraseña coincide con su hash.
        
        Args:
            plain_password: Contraseña en texto plano
            hashed_password: Contraseña hasheada
            
        Returns:
            True si coinciden, False si no
        """
        try:
            password_bytes = plain_password.encode('utf-8')
            hash_bytes = hashed_password.encode('utf-8')
            return bcrypt.checkpw(password_bytes, hash_bytes)
        except Exception as e:
            # Cualquier error, retornar False
            print(f"Error verificando contraseña: {e}")
            return False
    
    def register_user(self, register_data: RegisterRequest) -> Tuple[User, Customer]:
        """
        Registra un nuevo usuario y su cliente asociado.
        
        Proceso:
        1. Valida que el email no exista
        2. Genera username único
        3. Hashea la contraseña
        4. Crea el usuario con roleId=2 (customer)
        5. Genera DNI único
        6. Crea el registro de cliente
        7. Todo en transacción atómica
        
        Args:
            register_data: Datos de registro
            
        Returns:
            Tupla (Usuario, Cliente) creados
            
        Raises:
            ValueError: Si el email ya existe o hay error en validación
        """
        # 1. Verificar que el email no exista
        existing_user = self.db.query(User).filter(User.email == register_data.email).first()
        if existing_user:
            raise ValueError("Ya existe una cuenta con este correo electrónico.")
        
        try:
            # 2. Generar username único
            username = generate_username(register_data.email, self.db)
            
            # 3. Dividir nombre completo
            name, lastname = split_full_name(register_data.name)
            
            # 4. Obtener role_id de customer
            customer_role_id = get_customer_role_id(self.db)
            
            # 5. Crear usuario con contraseña hasheada
            user = User(
                username=username,
                name=name,
                email=register_data.email,
                password=self._hash_password(register_data.password),
                role_id=customer_role_id
            )
            
            self.db.add(user)
            self.db.flush()  # Para obtener el user.id
            
            # 6. Generar DNI único
            dni = generate_unique_dni(user.id, self.db)
            
            # 7. Crear cliente asociado
            customer = Customer(
                name=name,
                lastname=lastname,
                dni=dni,
                user_id=user.id
            )
            
            self.db.add(customer)
            self.db.commit()
            self.db.refresh(user)
            self.db.refresh(customer)
            
            return (user, customer)
            
        except Exception as e:
            self.db.rollback()
            raise ValueError(f"Error al crear la cuenta: {str(e)}")
    
    def authenticate_user(self, login_data: LoginRequest) -> Optional[User]:
        """
        Autentica un usuario con email y contraseña.
        
        Args:
            login_data: Datos de login
            
        Returns:
            Usuario si las credenciales son válidas, None si no
        """
        # Buscar usuario por email
        user = self.db.query(User).filter(User.email == login_data.email).first()
        
        if not user:
            return None
        
        # Verificar contraseña
        if not self._verify_password(login_data.password, user.password):
            return None
        
        return user
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """
        Obtiene un usuario por su email.
        
        Args:
            email: Email del usuario
            
        Returns:
            Usuario si existe, None si no
        """
        return self.db.query(User).filter(User.email == email).first()
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """
        Obtiene un usuario por su ID.
        
        Args:
            user_id: ID del usuario
            
        Returns:
            Usuario si existe, None si no
        """
        return self.db.query(User).filter(User.id == user_id).first()
