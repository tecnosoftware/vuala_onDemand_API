"""
Controlador para manejar las peticiones HTTP relacionadas con socios de entrega.
"""
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.delivery_partner import DeliveryPartnerCreate, DeliveryPartnerUpdate, DeliveryPartnerResponse, DeliveryPartnerList
from app.services.delivery_partner_service import DeliveryPartnerService


class DeliveryPartnerController:
    """Controlador para operaciones CRUD de socios de entrega."""
    
    def __init__(self, db: Session):
        self.service = DeliveryPartnerService(db)
    
    def create_partner(self, partner_data: DeliveryPartnerCreate) -> DeliveryPartnerResponse:
        """Crea un nuevo socio de entrega."""
        try:
            partner = self.service.create_partner(partner_data)
            return DeliveryPartnerResponse.model_validate(partner)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al crear socio: {str(e)}"
            )
    
    def get_partner(self, partner_id: int) -> DeliveryPartnerResponse:
        """Obtiene un socio por ID."""
        partner = self.service.get_partner(partner_id)
        if not partner:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Socio no encontrado"
            )
        return DeliveryPartnerResponse.model_validate(partner)
    
    def get_all_partners(self, skip: int = 0, limit: int = 100) -> DeliveryPartnerList:
        """Obtiene todos los socios con paginación."""
        partners = self.service.get_all_partners(skip=skip, limit=limit)
        partners_response = [DeliveryPartnerResponse.model_validate(p) for p in partners]
        return DeliveryPartnerList(total=len(partners_response), partners=partners_response)
    
    def get_active_partners(self) -> DeliveryPartnerList:
        """Obtiene socios activos."""
        partners = self.service.get_active_partners()
        partners_response = [DeliveryPartnerResponse.model_validate(p) for p in partners]
        return DeliveryPartnerList(total=len(partners_response), partners=partners_response)
    
    def update_partner(self, partner_id: int, partner_data: DeliveryPartnerUpdate) -> DeliveryPartnerResponse:
        """Actualiza un socio."""
        try:
            partner = self.service.update_partner(partner_id, partner_data)
            if not partner:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Socio no encontrado"
                )
            return DeliveryPartnerResponse.model_validate(partner)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al actualizar socio: {str(e)}"
            )
    
    def delete_partner(self, partner_id: int) -> dict:
        """Elimina un socio."""
        deleted = self.service.delete_partner(partner_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Socio no encontrado"
            )
        return {"message": "Socio eliminado exitosamente", "partner_id": partner_id}
