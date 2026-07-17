from sqlalchemy import (
    Boolean, Column, Integer, Numeric, String, Text, Enum as SAEnum,
    ForeignKey, TIMESTAMP, func
)
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.models.enums import PrioridadEnum, EstadoEnum


class Empresa(Base):
    __tablename__ = "Empresa"

    idEmpresa     = Column(Integer, primary_key=True, autoincrement=True)
    nombreEmpresa = Column(String(255), nullable=False)
    rubro         = Column(String(255), nullable=False)

    areas    = relationship("Area",    back_populates="empresa", cascade="all, delete")
    usuarios = relationship("Usuario", back_populates="empresa", cascade="all, delete")


class Area(Base):
    __tablename__ = "Area"

    idArea      = Column(Integer, primary_key=True, autoincrement=True)
    idEmpresa   = Column(Integer, ForeignKey("Empresa.idEmpresa", ondelete="CASCADE"), nullable=False)
    nombreArea  = Column(String(255), nullable=False)

    empresa  = relationship("Empresa", back_populates="areas")
    usuarios = relationship("Usuario", back_populates="area")
    tickets  = relationship("Ticket",  back_populates="area")


class Usuario(Base):
    __tablename__ = "Usuario"

    idUsuario = Column(Integer, primary_key=True, autoincrement=True)
    idEmpresa = Column(Integer, ForeignKey("Empresa.idEmpresa", ondelete="CASCADE"), nullable=False)
    idArea    = Column(Integer, ForeignKey("Area.idArea",    ondelete="SET NULL"), nullable=False)
    nombre    = Column(String(100), nullable=False)
    apellido1 = Column(String(100), nullable=False)
    apellido2 = Column(String(100))
    nickName  = Column(String(100), nullable=False, unique=True)
    password  = Column(String(255), nullable=False)
    correo    = Column(String(255), nullable=False, unique=True)

    empresa  = relationship("Empresa", back_populates="usuarios")
    area     = relationship("Area",    back_populates="usuarios")
    soporte  = relationship("Soporte", back_populates="usuario", uselist=False)
    tickets_reportados = relationship("Ticket",         back_populates="usuario",    foreign_keys="Ticket.idUsuario")
    historiales        = relationship("HistorialTicket", back_populates="usuario")
    comentarios        = relationship("ComentarioTicket", back_populates="usuario")


class Categoria(Base):
    __tablename__ = "Categoria"

    idCategoria     = Column(Integer, primary_key=True, autoincrement=True)
    nombreCategoria = Column(String(255), nullable=False, unique=True)

    tickets = relationship("Ticket", back_populates="categoria")


class Soporte(Base):
    __tablename__ = "Soporte"

    idSoporte   = Column(Integer, primary_key=True, autoincrement=True)
    idUsuario   = Column(Integer, ForeignKey("Usuario.idUsuario", ondelete="CASCADE"), nullable=False)
    responsable = Column(Boolean, nullable=False, default=False)
    activo      = Column(Boolean, nullable=False, default=True)

    usuario = relationship("Usuario", back_populates="soporte")
    tickets = relationship("Ticket",  back_populates="soporte")


class Ticket(Base):
    __tablename__ = "Ticket"

    idTicket         = Column(Integer, primary_key=True, autoincrement=True)
    idUsuario        = Column(Integer, ForeignKey("Usuario.idUsuario"),  nullable=False)
    idSoporte        = Column(Integer, ForeignKey("Soporte.idSoporte"),  nullable=True)
    idArea           = Column(Integer, ForeignKey("Area.idArea"),        nullable=True)
    idCategoria      = Column(Integer, ForeignKey("Categoria.idCategoria"), nullable=True)
    numeroTicket     = Column(String(20), unique=True)
    fechaCreacion    = Column(TIMESTAMP, nullable=False, server_default=func.now())
    fechaActualizado = Column(TIMESTAMP, nullable=False, server_default=func.now(), onupdate=func.now())
    prioridad        = Column(SAEnum(PrioridadEnum, name="prioridad_enum", create_type=False), nullable=False, default=PrioridadEnum.BAJA)
    nivelDeConfianza = Column(Numeric(5, 2))
    justificacionIA  = Column(Text)
    estado           = Column(SAEnum(EstadoEnum, name="estado_enum", create_type=False), nullable=False, default=EstadoEnum.ABIERTO)

    usuario   = relationship("Usuario",  back_populates="tickets_reportados", foreign_keys=[idUsuario])
    soporte   = relationship("Soporte",  back_populates="tickets")
    area      = relationship("Area",     back_populates="tickets")
    categoria = relationship("Categoria", back_populates="tickets")
    historial    = relationship("HistorialTicket",  back_populates="ticket", cascade="all, delete")
    comentarios  = relationship("ComentarioTicket", back_populates="ticket", cascade="all, delete")


class HistorialTicket(Base):
    __tablename__ = "HistorialTicket"

    idHistorial    = Column(Integer, primary_key=True, autoincrement=True)
    idTicket       = Column(Integer, ForeignKey("Ticket.idTicket", ondelete="CASCADE"), nullable=False)
    idUsuario      = Column(Integer, ForeignKey("Usuario.idUsuario"), nullable=False)
    estadoAnterior = Column(SAEnum(EstadoEnum, name="estado_enum", create_type=False), nullable=False)
    estadoNuevo    = Column(SAEnum(EstadoEnum, name="estado_enum", create_type=False), nullable=False)
    fechaCambio    = Column(TIMESTAMP, nullable=False, server_default=func.now())

    ticket  = relationship("Ticket",  back_populates="historial")
    usuario = relationship("Usuario", back_populates="historiales")


class ComentarioTicket(Base):
    __tablename__ = "ComentarioTicket"

    idComentario    = Column(Integer, primary_key=True, autoincrement=True)
    idTicket        = Column(Integer, ForeignKey("Ticket.idTicket", ondelete="CASCADE"), nullable=False)
    idUsuario       = Column(Integer, ForeignKey("Usuario.idUsuario"), nullable=False)
    comentario      = Column(Text, nullable=False)
    archivoAdjunto  = Column(String(500))
    fechaComentario = Column(TIMESTAMP, nullable=False, server_default=func.now())

    ticket  = relationship("Ticket",  back_populates="comentarios")
    usuario = relationship("Usuario", back_populates="comentarios")
