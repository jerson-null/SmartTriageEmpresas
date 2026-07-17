from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.models import Soporte, Usuario, Area
from app.schemas.schemas import (
    ActualizarActivoRequest, ActualizarResponsableRequest,
    SoporteResponse, SoporteConNombreResponse,
)
from app.services.services import actualizar_soporte_activo, actualizar_soporte_responsable

router = APIRouter(prefix="/soporte", tags=["Soporte"])


@router.get(
    "",
    response_model=list[SoporteConNombreResponse],
    summary="Listar todo el personal de soporte",
)
async def get_soporte(db: AsyncSession = Depends(get_db)):
    """Devuelve todos los registros de Soporte con nombre del técnico y su área."""
    result = await db.execute(
        select(Soporte)
        .options(selectinload(Soporte.usuario).selectinload(Usuario.area))
        .order_by(Soporte.idSoporte)
    )
    items = []
    for s in result.scalars().all():
        u = s.usuario
        items.append(SoporteConNombreResponse(
            idSoporte=s.idSoporte,
            idUsuario=s.idUsuario,
            nombre=u.nombre,
            apellido1=u.apellido1,
            nickName=u.nickName,
            nombreArea=u.area.nombreArea if u.area else None,
            responsable=s.responsable,
            activo=s.activo,
        ))
    return items


@router.patch(
    "/{idSoporte}/area-responsable",
    response_model=SoporteResponse,
    summary="Actualizar flag responsable de soporte",
)
async def patch_responsable(
    idSoporte: int,
    data: ActualizarResponsableRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Cambia el flag **responsable** de un registro de Soporte.
    - `responsable=true`  → el técnico es el responsable del área (recibirá tickets).
    - `responsable=false` → ya no será asignado automáticamente.
    """
    return await actualizar_soporte_responsable(idSoporte, data, db)


@router.patch(
    "/{idSoporte}/activo",
    response_model=SoporteResponse,
    summary="Activar o desactivar técnico de soporte",
)
async def patch_activo(
    idSoporte: int,
    data: ActualizarActivoRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Cambia el flag **activo** de un registro de Soporte.
    Un técnico inactivo no recibirá tickets nuevos.
    """
    return await actualizar_soporte_activo(idSoporte, data, db)
