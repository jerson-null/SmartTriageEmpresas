import enum


class PrioridadEnum(str, enum.Enum):
    BAJA = "BAJA"
    MEDIA = "MEDIA"
    ALTA = "ALTA"
    URGENTE = "URGENTE"


class EstadoEnum(str, enum.Enum):
    EN_PROCESO = "EN_PROCESO"
    ABIERTO = "ABIERTO"
    RESUELTO = "RESUELTO"
    PENDIENTE_APROBACION = "PENDIENTE_APROBACION"
