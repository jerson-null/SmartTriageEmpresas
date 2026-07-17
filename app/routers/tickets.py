from fastapi import APIRouter, Depends, Query, status
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.schemas import (
    ActualizarEstadoRequest, TicketCreate, TicketResponse,
)
from app.services.services import actualizar_estado_ticket, crear_ticket, listar_tickets

router = APIRouter(prefix="/tickets", tags=["Tickets"])


@router.get(
    "",
    response_model=list[TicketResponse],
    summary="Listar tickets",
)
async def get_tickets(
    idUsuario: Optional[int] = Query(None, description="Filtra tickets reportados por este usuario (empleado)"),
    idArea:    Optional[int] = Query(None, description="Filtra tickets del área de un técnico"),
    idSoporte: Optional[int] = Query(None, description="Filtra tickets asignados a este soporte"),
    db: AsyncSession = Depends(get_db),
):
    """
    Devuelve tickets filtrados:
    - **Empleado** → pasa `idUsuario` para ver sus propios tickets
    - **Técnico**  → pasa `idArea` para ver todos los tickets de su área,
                     o `idSoporte` para ver solo los asignados a él
    """
    return await listar_tickets(db, id_usuario=idUsuario, id_area=idArea, id_soporte=idSoporte)


@router.post(
    "",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear ticket con clasificación IA",
)
async def post_crear_ticket(data: TicketCreate, db: AsyncSession = Depends(get_db)):
    """
    Flujo completo de creación de ticket:
    1. Recibe `idUsuario` + `descripcion`.
    2. Envía la descripción a **Gemini** para clasificar categoría, área, prioridad y confianza.
    3. Resuelve `idCategoria`, `idArea` e `idSoporte` (técnico responsable y activo).
    4. Inserta el ticket con estado inicial **ABIERTO**.
    5. El `numeroTicket` (TKT-XXXX) es generado por un **trigger de Postgres**.
    """
    return await crear_ticket(data, db)


@router.patch(
    "/{idTicket}/estado",
    response_model=TicketResponse,
    summary="Actualizar estado del ticket",
)
async def patch_estado_ticket(
    idTicket: int,
    data: ActualizarEstadoRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Cambia el estado del ticket y registra el cambio en **HistorialTicket**.
    - Estados válidos: `ABIERTO`, `EN_PROCESO`, `PENDIENTE_APROBACION`, `RESUELTO`.
    - Requiere `idUsuario` del actor del cambio (para el historial).
    """
    return await actualizar_estado_ticket(idTicket, data, db)
