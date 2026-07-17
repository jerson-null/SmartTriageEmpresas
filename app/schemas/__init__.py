# app/schemas/__init__.py
from app.schemas.schemas import (
    EmpresaCreate, EmpresaResponse,
    AreaCreate, AreaResponse,
    CategoriaCreate, CategoriaResponse,
    UsuarioCreate, UsuarioResponse,
    LoginRequest, LoginResponse,
    SoporteResponse, ActualizarResponsableRequest, ActualizarActivoRequest,
    TicketCreate, TicketResponse, ActualizarEstadoRequest,
    HistorialTicketResponse, ComentarioCreate, ComentarioResponse,
)

__all__ = [
    "EmpresaCreate", "EmpresaResponse",
    "AreaCreate", "AreaResponse",
    "CategoriaCreate", "CategoriaResponse",
    "UsuarioCreate", "UsuarioResponse",
    "LoginRequest", "LoginResponse",
    "SoporteResponse", "ActualizarResponsableRequest", "ActualizarActivoRequest",
    "TicketCreate", "TicketResponse", "ActualizarEstadoRequest",
    "HistorialTicketResponse", "ComentarioCreate", "ComentarioResponse",
]
