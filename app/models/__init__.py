# app/models/__init__.py
from app.models.models import (
    Empresa, Area, Usuario, Categoria,
    Soporte, Ticket, HistorialTicket, ComentarioTicket,
)

__all__ = [
    "Empresa", "Area", "Usuario", "Categoria",
    "Soporte", "Ticket", "HistorialTicket", "ComentarioTicket",
]
