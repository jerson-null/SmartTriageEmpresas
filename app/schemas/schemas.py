from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.models.enums import PrioridadEnum, EstadoEnum


# ─────────────────────────────────────────────
# Empresa
# ─────────────────────────────────────────────
class EmpresaCreate(BaseModel):
    nombreEmpresa: str = Field(..., min_length=1, max_length=255)
    rubro: str         = Field(..., min_length=1, max_length=255)


class EmpresaResponse(BaseModel):
    idEmpresa: int
    nombreEmpresa: str
    rubro: str

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────
# Area
# ─────────────────────────────────────────────
class AreaCreate(BaseModel):
    idEmpresa: int
    nombreArea: str = Field(..., min_length=1, max_length=255)


class AreaResponse(BaseModel):
    idArea: int
    idEmpresa: int
    nombreArea: str

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────
# Categoria
# ─────────────────────────────────────────────
class CategoriaCreate(BaseModel):
    nombreCategoria: str = Field(..., min_length=1, max_length=255)


class CategoriaResponse(BaseModel):
    idCategoria: int
    nombreCategoria: str

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────
# Usuario
# ─────────────────────────────────────────────
class UsuarioCreate(BaseModel):
    idEmpresa: int
    idArea: int
    nombre: str    = Field(..., min_length=1, max_length=100)
    apellido1: str = Field(..., min_length=1, max_length=100)
    apellido2: Optional[str] = Field(None, max_length=100)
    nickName: str  = Field(..., min_length=3, max_length=100)
    password: str  = Field(..., min_length=6)
    correo: EmailStr


class UsuarioResponse(BaseModel):
    idUsuario: int
    idEmpresa: int
    idArea: int
    nombre: str
    apellido1: str
    apellido2: Optional[str]
    nickName: str
    correo: str

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────
# Login
# ─────────────────────────────────────────────
class LoginRequest(BaseModel):
    nickName: str
    password: str


class LoginResponse(BaseModel):
    idUsuario: int
    idArea: int
    nombreArea: Optional[str] = None   # nombre del área del usuario
    nickName: str
    nombre: str
    correo: str
    tipoUsuario: str   # "Empleado" | "Técnico"
    idSoporte: Optional[int] = None


# ─────────────────────────────────────────────
# Soporte
# ─────────────────────────────────────────────
class SoporteResponse(BaseModel):
    idSoporte: int
    idUsuario: int
    responsable: bool
    activo: bool

    model_config = {"from_attributes": True}


class ActualizarResponsableRequest(BaseModel):
    responsable: bool


class ActualizarActivoRequest(BaseModel):
    activo: bool


class SoporteConNombreResponse(BaseModel):
    """Soporte enriquecido con nombre del técnico y área."""
    idSoporte: int
    idUsuario: int
    nombre: str
    apellido1: str
    nickName: str
    nombreArea: Optional[str] = None
    responsable: bool
    activo: bool

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────
# Ticket
# ─────────────────────────────────────────────
class TicketCreate(BaseModel):
    idUsuario: int
    descripcion: str = Field(..., min_length=10)


class TicketResponse(BaseModel):
    idTicket: int
    idUsuario: int
    idSoporte: Optional[int]
    idArea: Optional[int]
    idCategoria: Optional[int]
    numeroTicket: Optional[str]
    fechaCreacion: Optional[datetime]
    fechaActualizado: Optional[datetime]
    prioridad: PrioridadEnum
    nivelDeConfianza: Optional[Decimal]
    justificacionIA: Optional[str]
    estado: EstadoEnum

    model_config = {"from_attributes": True}


class ActualizarEstadoRequest(BaseModel):
    idUsuario: int      # quien realiza el cambio (para historial)
    estadoNuevo: EstadoEnum


# ─────────────────────────────────────────────
# HistorialTicket
# ─────────────────────────────────────────────
class HistorialTicketResponse(BaseModel):
    idHistorial: int
    idTicket: int
    idUsuario: int
    estadoAnterior: EstadoEnum
    estadoNuevo: EstadoEnum
    fechaCambio: Optional[datetime]

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────
# ComentarioTicket
# ─────────────────────────────────────────────
class ComentarioCreate(BaseModel):
    idTicket: int
    idUsuario: int
    comentario: str      = Field(..., min_length=1)
    archivoAdjunto: Optional[str] = None


class ComentarioResponse(BaseModel):
    idComentario: int
    idTicket: int
    idUsuario: int
    comentario: str
    archivoAdjunto: Optional[str]
    fechaComentario: Optional[datetime]

    model_config = {"from_attributes": True}
