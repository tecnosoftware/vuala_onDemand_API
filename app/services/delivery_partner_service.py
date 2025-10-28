"""
Capa de servicio para la lógica de negocio de socios de entrega.
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.delivery_partner import DeliveryPartner
from app.schemas.delivery_partner import DeliveryPartnerCreate, DeliveryPartnerUpdate
from app.core.db_factory import RepositoryFactory


class DeliveryPartnerService:
    """Servicio para manejar la lógica de negocio de socios de entrega."""
    
    def __init__(self, db: Session):
        self.db = db
        self.repository = RepositoryFactory.create_sqlalchemy_repository(db=db, model=DeliveryPartner)
    
    def create_partner(self, partner_data: DeliveryPartnerCreate) -> DeliveryPartner:
        """
        Crea un nuevo socio de entrega.
        
        Args:
            partner_data: Datos del socio a crear
            
        Returns:
            Socio creado
            
        Raises:
            ValueError: Si el email ya existe
        """
        existing = self.db.query(DeliveryPartner).filter(
            DeliveryPartner.email == partner_data.email
        ).first()
        if existing:
            raise ValueError("El email ya está registrado")
        
        return self.repository.create(partner_data.model_dump())
    
    def get_partner(self, partner_id: int) -> Optional[DeliveryPartner]:
        """Obtiene un socio por ID."""
        return self.repository.get(partner_id)
    
    def get_partner_by_email(self, email: str) -> Optional[DeliveryPartner]:
        """Obtiene un socio por email."""
        return self.db.query(DeliveryPartner).filter(DeliveryPartner.email == email).first()
    
    def get_all_partners(self, skip: int = 0, limit: int = 100) -> List[DeliveryPartner]:
        """Obtiene todos los socios con paginación."""
        return self.repository.get_all(skip=skip, limit=limit)
    
    def get_active_partners(self) -> List[DeliveryPartner]:
        """Obtiene socios activos."""
        return self.db.query(DeliveryPartner).filter(
            DeliveryPartner.status == "active"
        ).all()
    
    def update_partner(self, partner_id: int, partner_data: DeliveryPartnerUpdate) -> Optional[DeliveryPartner]:
        """Actualiza un socio."""
        partner = self.get_partner(partner_id)
        if not partner:
            return None
        
        update_dict = partner_data.model_dump(exclude_unset=True)
        
        # Verificar si se está cambiando el email y si ya existe
        if "email" in update_dict and update_dict["email"] != partner.email:
            existing = self.db.query(DeliveryPartner).filter(
                DeliveryPartner.email == update_dict["email"]
            ).first()
            if existing:
                raise ValueError("El email ya está registrado")
        
        return self.repository.update(partner_id, update_dict)
    
    def delete_partner(self, partner_id: int) -> bool:
        """Elimina un socio."""
        return self.repository.delete(partner_id)
