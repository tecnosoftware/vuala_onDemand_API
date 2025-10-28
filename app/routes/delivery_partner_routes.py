"""
Rutas de la API para socios de entrega.
"""
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.controllers.delivery_partner_controller import DeliveryPartnerController
from app.schemas.delivery_partner import DeliveryPartnerCreate, DeliveryPartnerUpdate, DeliveryPartnerResponse, DeliveryPartnerList


router = APIRouter(
    prefix="/delivery-partners",
    tags=["delivery-partners"],
    responses={404: {"description": "No encontrado"}}
)


@router.post(
    "/",
    response_model=DeliveryPartnerResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear nuevo socio de entrega",
    description="Crea un nuevo socio de entrega en el sistema"
)
def create_partner(
    partner_data: DeliveryPartnerCreate,
    db: Session = Depends(get_db)
):
    """Endpoint para crear un nuevo socio de entrega."""
    controller = DeliveryPartnerController(db)
    return controller.create_partner(partner_data)


@router.get(
    "/{partner_id}",
    response_model=DeliveryPartnerResponse,
    summary="Obtener socio por ID",
    description="Obtiene la información de un socio específico por su ID"
)
def get_partner(
    partner_id: int,
    db: Session = Depends(get_db)
):
    """Endpoint para obtener un socio por ID."""
    controller = DeliveryPartnerController(db)
    return controller.get_partner(partner_id)


@router.get(
    "/",
    response_model=DeliveryPartnerList,
    summary="Listar todos los socios",
    description="Obtiene una lista de todos los socios de entrega con paginación"
)
def get_all_partners(
    skip: int = Query(0, ge=0, description="Cantidad de registros a saltar"),
    limit: int = Query(100, ge=1, le=1000, description="Límite de registros a retornar"),
    db: Session = Depends(get_db)
):
    """Endpoint para obtener todos los socios."""
    controller = DeliveryPartnerController(db)
    return controller.get_all_partners(skip=skip, limit=limit)


@router.get(
    "/active/list",
    response_model=DeliveryPartnerList,
    summary="Listar socios activos",
    description="Obtiene una lista de socios de entrega activos"
)
def get_active_partners(
    db: Session = Depends(get_db)
):
    """Endpoint para obtener socios activos."""
    controller = DeliveryPartnerController(db)
    return controller.get_active_partners()


@router.put(
    "/{partner_id}",
    response_model=DeliveryPartnerResponse,
    summary="Actualizar socio",
    description="Actualiza la información de un socio existente"
)
def update_partner(
    partner_id: int,
    partner_data: DeliveryPartnerUpdate,
    db: Session = Depends(get_db)
):
    """Endpoint para actualizar un socio."""
    controller = DeliveryPartnerController(db)
    return controller.update_partner(partner_id, partner_data)


@router.delete(
    "/{partner_id}",
    status_code=status.HTTP_200_OK,
    summary="Eliminar socio",
    description="Elimina un socio del sistema"
)
def delete_partner(
    partner_id: int,
    db: Session = Depends(get_db)
):
    """Endpoint para eliminar un socio."""
    controller = DeliveryPartnerController(db)
    return controller.delete_partner(partner_id)
