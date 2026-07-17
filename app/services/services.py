"""
Servicios de negocio: auth, tickets, soporte.
Toda la lógica de base de datos está aquí; los routers solo orquestan.
"""

import logging
from typing import Optional

from fastapi import HTTPException
from passlib.context import CryptContext
from sqlalchemy import select, update, or_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import (
    Area, Categoria, ComentarioTicket, Empresa, HistorialTicket,
    Soporte, Ticket, Usuario,
)
from app.models.enums import EstadoEnum
from app.schemas.schemas import (
    ActualizarActivoRequest, ActualizarEstadoRequest,
    ActualizarResponsableRequest, AreaCreate, CategoriaCreate,
    ComentarioCreate, EmpresaCreate, LoginRequest, LoginResponse,
    TicketCreate, UsuarioCreate,
)
from app.services.ia_clasificador import clasificar_ticket

logger = logging.getLogger(__name__)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ─────────────────────────────────────────────────────────────────────────────
# Helpers internos
# ─────────────────────────────────────────────────────────────────────────────

def _hash_password(plain: str) -> str:
    return pwd_context.hash(plain)


def _verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


async def _get_or_404(session: AsyncSession, model, pk_value: int, pk_field: str = None):
    """Obtiene un registro por PK o lanza 404."""
    obj = await session.get(model, pk_value)
    if obj is None:
        name = model.__tablename__
        raise HTTPException(status_code=404, detail=f"{name} con id={pk_value} no encontrado.")
    return obj


# ─────────────────────────────────────────────────────────────────────────────
# Auth / Login
# ─────────────────────────────────────────────────────────────────────────────

async def iniciar_sesion(data: LoginRequest, db: AsyncSession) -> LoginResponse:
    result = await db.execute(
        select(Usuario)
        .options(selectinload(Usuario.area))
        .where(Usuario.nickName == data.nickName)
    )
    usuario: Optional[Usuario] = result.scalar_one_or_none()

    if usuario is None or not _verify_password(data.password, usuario.password):
        raise HTTPException(status_code=401, detail="Credenciales inválidas.")

    # Determinar tipo
    soporte_result = await db.execute(
        select(Soporte).where(Soporte.idUsuario == usuario.idUsuario)
    )
    soporte: Optional[Soporte] = soporte_result.scalar_one_or_none()

    tipo = "Técnico" if soporte is not None else "Empleado"

    return LoginResponse(
        idUsuario=usuario.idUsuario,
        idArea=usuario.idArea,
        nombreArea=usuario.area.nombreArea if usuario.area else None,
        nickName=usuario.nickName,
        nombre=usuario.nombre,
        correo=usuario.correo,
        tipoUsuario=tipo,
        idSoporte=soporte.idSoporte if soporte else None,
    )


# ─────────────────────────────────────────────────────────────────────────────
# Empresa
# ─────────────────────────────────────────────────────────────────────────────

async def crear_empresa(data: EmpresaCreate, db: AsyncSession) -> Empresa:
    empresa = Empresa(**data.model_dump())
    db.add(empresa)
    await db.flush()
    await db.refresh(empresa)
    return empresa


# ─────────────────────────────────────────────────────────────────────────────
# Area
# ─────────────────────────────────────────────────────────────────────────────

async def crear_area(data: AreaCreate, db: AsyncSession) -> Area:
    await _get_or_404(db, Empresa, data.idEmpresa)
    area = Area(**data.model_dump())
    db.add(area)
    await db.flush()
    await db.refresh(area)
    return area


# ─────────────────────────────────────────────────────────────────────────────
# Categoria
# ─────────────────────────────────────────────────────────────────────────────

async def crear_categoria(data: CategoriaCreate, db: AsyncSession) -> Categoria:
    categoria = Categoria(**data.model_dump())
    db.add(categoria)
    await db.flush()
    await db.refresh(categoria)
    return categoria


# ─────────────────────────────────────────────────────────────────────────────
# Usuario
# ─────────────────────────────────────────────────────────────────────────────

async def crear_usuario(data: UsuarioCreate, db: AsyncSession) -> Usuario:
    await _get_or_404(db, Empresa, data.idEmpresa)
    await _get_or_404(db, Area, data.idArea)

    payload = data.model_dump()
    payload["password"] = _hash_password(payload["password"])

    usuario = Usuario(**payload)
    db.add(usuario)
    await db.flush()
    await db.refresh(usuario)
    return usuario


# ─────────────────────────────────────────────────────────────────────────────
# Soporte
# ─────────────────────────────────────────────────────────────────────────────

async def actualizar_soporte_responsable(
    id_soporte: int, data: ActualizarResponsableRequest, db: AsyncSession
) -> Soporte:
    soporte = await _get_or_404(db, Soporte, id_soporte)
    soporte.responsable = data.responsable
    await db.flush()
    await db.refresh(soporte)
    return soporte


async def actualizar_soporte_activo(
    id_soporte: int, data: ActualizarActivoRequest, db: AsyncSession
) -> Soporte:
    soporte = await _get_or_404(db, Soporte, id_soporte)
    soporte.activo = data.activo
    await db.flush()
    await db.refresh(soporte)
    return soporte


# ─────────────────────────────────────────────────────────────────────────────
# Ticket
# ─────────────────────────────────────────────────────────────────────────────

async def _resolver_categoria_por_nombre(nombre: str, db: AsyncSession) -> Optional[int]:
    result = await db.execute(
        select(Categoria).where(Categoria.nombreCategoria == nombre)
    )
    cat = result.scalar_one_or_none()
    return cat.idCategoria if cat else None


async def _resolver_area_por_nombre(nombre: str, id_empresa: int, db: AsyncSession) -> Optional[tuple[int, int]]:
    """Devuelve (idArea, idArea) buscando por nombreArea dentro de la empresa."""
    result = await db.execute(
        select(Area).where(Area.nombreArea == nombre, Area.idEmpresa == id_empresa)
    )
    area = result.scalar_one_or_none()
    if area:
        return area.idArea, area.idArea
    # Si no encontró en esa empresa, busca sin filtro de empresa
    result2 = await db.execute(
        select(Area).where(Area.nombreArea == nombre)
    )
    area2 = result2.scalars().first()
    return (area2.idArea, area2.idArea) if area2 else (None, None)


async def _resolver_soporte_para_area(id_area: int, db: AsyncSession) -> Optional[int]:
    """Busca un técnico responsable y activo para el área dada."""
    result = await db.execute(
        select(Soporte)
        .join(Usuario, Soporte.idUsuario == Usuario.idUsuario)
        .where(
            Usuario.idArea == id_area,
            Soporte.responsable == True,
            Soporte.activo == True,
        )
        .limit(1)
    )
    soporte = result.scalar_one_or_none()
    return soporte.idSoporte if soporte else None


async def crear_ticket(data: TicketCreate, db: AsyncSession) -> Ticket:
    # Validar que el usuario existe
    usuario = await _get_or_404(db, Usuario, data.idUsuario)

    # Llamar a Gemini
    clasificacion = await clasificar_ticket(data.descripcion)
    logger.info("Clasificación IA: %s", clasificacion)

    # Resolver idCategoria
    id_categoria = await _resolver_categoria_por_nombre(clasificacion["categoria"], db)

    # Resolver idArea
    id_area, _ = await _resolver_area_por_nombre(
        clasificacion["area"], usuario.idEmpresa, db
    )

    # Resolver idSoporte
    id_soporte = None
    if id_area:
        id_soporte = await _resolver_soporte_para_area(id_area, db)

    ticket = Ticket(
        idUsuario=data.idUsuario,
        idSoporte=id_soporte,
        idArea=id_area,
        idCategoria=id_categoria,
        prioridad=clasificacion["prioridad"],
        nivelDeConfianza=clasificacion["confianza"],
        justificacionIA=clasificacion["justificacion"],
        estado=EstadoEnum.ABIERTO,
    )
    db.add(ticket)
    await db.flush()
    await db.refresh(ticket)
    return ticket


async def actualizar_estado_ticket(
    id_ticket: int, data: ActualizarEstadoRequest, db: AsyncSession
) -> Ticket:
    ticket = await _get_or_404(db, Ticket, id_ticket)
    await _get_or_404(db, Usuario, data.idUsuario)

    estado_anterior = ticket.estado

    if estado_anterior == data.estadoNuevo:
        raise HTTPException(
            status_code=400,
            detail=f"El ticket ya tiene el estado '{data.estadoNuevo}'.",
        )

    # Insertar historial ANTES de cambiar el estado
    historial = HistorialTicket(
        idTicket=id_ticket,
        idUsuario=data.idUsuario,
        estadoAnterior=estado_anterior,
        estadoNuevo=data.estadoNuevo,
    )
    db.add(historial)

    # Actualizar estado del ticket
    ticket.estado = data.estadoNuevo

    await db.flush()
    await db.refresh(ticket)
    return ticket


async def listar_tickets(
    db: AsyncSession,
    id_usuario: Optional[int] = None,
    id_area: Optional[int] = None,
    id_soporte: Optional[int] = None,
) -> list[Ticket]:
    """
    Lista tickets con filtros opcionales:
    - id_usuario  → tickets reportados por ese empleado
    - id_area     → tickets asignados al área del técnico
    - id_soporte  → tickets asignados a ese técnico específico
    """
    query = select(Ticket).order_by(Ticket.fechaCreacion.desc())

    if id_usuario is not None:
        query = query.where(Ticket.idUsuario == id_usuario)
    if id_area is not None:
        query = query.where(Ticket.idArea == id_area)
    if id_soporte is not None:
        query = query.where(Ticket.idSoporte == id_soporte)

    result = await db.execute(query)
    return list(result.scalars().all())
