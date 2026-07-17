-- ============================================================
-- SCRIPT DDL - Sistema Help Desk Empresarial con IA
-- PostgreSQL 14+
-- ============================================================

-- Tipos ENUM nativos
CREATE TYPE prioridad_enum AS ENUM ('BAJA', 'MEDIA', 'ALTA', 'URGENTE');
CREATE TYPE estado_enum    AS ENUM ('EN_PROCESO', 'ABIERTO', 'RESUELTO', 'PENDIENTE_APROBACION');

-- Tabla Empresa
CREATE TABLE "Empresa" (
    "idEmpresa"     SERIAL PRIMARY KEY,
    "nombreEmpresa" VARCHAR(255) NOT NULL,
    "rubro"         VARCHAR(255) NOT NULL
);

-- Tabla Area
CREATE TABLE "Area" (
    "idArea"      SERIAL PRIMARY KEY,
    "idEmpresa"   INTEGER NOT NULL REFERENCES "Empresa"("idEmpresa") ON DELETE CASCADE,
    "nombreArea"  VARCHAR(255) NOT NULL
);

-- Tabla Usuario
CREATE TABLE "Usuario" (
    "idUsuario"  SERIAL PRIMARY KEY,
    "idEmpresa"  INTEGER NOT NULL REFERENCES "Empresa"("idEmpresa") ON DELETE CASCADE,
    "idArea"     INTEGER NOT NULL REFERENCES "Area"("idArea") ON DELETE SET NULL,
    "nombre"     VARCHAR(100) NOT NULL,
    "apellido1"  VARCHAR(100) NOT NULL,
    "apellido2"  VARCHAR(100),
    "nickName"   VARCHAR(100) NOT NULL UNIQUE,
    "password"   VARCHAR(255) NOT NULL,
    "correo"     VARCHAR(255) NOT NULL UNIQUE
);

-- Tabla Categoria
CREATE TABLE "Categoria" (
    "idCategoria"     SERIAL PRIMARY KEY,
    "nombreCategoria" VARCHAR(255) NOT NULL UNIQUE
);

-- Tabla Soporte
CREATE TABLE "Soporte" (
    "idSoporte"   SERIAL PRIMARY KEY,
    "idUsuario"   INTEGER NOT NULL REFERENCES "Usuario"("idUsuario") ON DELETE CASCADE,
    "responsable" BOOLEAN NOT NULL DEFAULT FALSE,
    "activo"      BOOLEAN NOT NULL DEFAULT TRUE
);

-- Tabla Ticket
CREATE TABLE "Ticket" (
    "idTicket"         SERIAL PRIMARY KEY,
    "idUsuario"        INTEGER NOT NULL REFERENCES "Usuario"("idUsuario"),
    "idSoporte"        INTEGER REFERENCES "Soporte"("idSoporte"),
    "idArea"           INTEGER REFERENCES "Area"("idArea"),
    "idCategoria"      INTEGER REFERENCES "Categoria"("idCategoria"),
    "numeroTicket"     VARCHAR(20) UNIQUE,
    "fechaCreacion"    TIMESTAMP NOT NULL DEFAULT NOW(),
    "fechaActualizado" TIMESTAMP NOT NULL DEFAULT NOW(),
    "prioridad"        prioridad_enum NOT NULL DEFAULT 'BAJA',
    "nivelDeConfianza" DECIMAL(5,2) CHECK ("nivelDeConfianza" BETWEEN 0 AND 100),
    "justificacionIA"  TEXT,
    "estado"           estado_enum NOT NULL DEFAULT 'ABIERTO'
);

-- Tabla HistorialTicket
CREATE TABLE "HistorialTicket" (
    "idHistorial"   SERIAL PRIMARY KEY,
    "idTicket"      INTEGER NOT NULL REFERENCES "Ticket"("idTicket") ON DELETE CASCADE,
    "idUsuario"     INTEGER NOT NULL REFERENCES "Usuario"("idUsuario"),
    "estadoAnterior" estado_enum NOT NULL,
    "estadoNuevo"    estado_enum NOT NULL,
    "fechaCambio"   TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Tabla ComentarioTicket
CREATE TABLE "ComentarioTicket" (
    "idComentario"   SERIAL PRIMARY KEY,
    "idTicket"       INTEGER NOT NULL REFERENCES "Ticket"("idTicket") ON DELETE CASCADE,
    "idUsuario"      INTEGER NOT NULL REFERENCES "Usuario"("idUsuario"),
    "comentario"     TEXT NOT NULL,
    "archivoAdjunto" VARCHAR(500),
    "fechaComentario" TIMESTAMP NOT NULL DEFAULT NOW()
);

-- ============================================================
-- TRIGGER: autogeneración de numeroTicket (formato TKT-0001)
-- ============================================================
CREATE OR REPLACE FUNCTION generar_numero_ticket()
RETURNS TRIGGER AS $$
DECLARE
    v_count INTEGER;
    v_numero VARCHAR(20);
BEGIN
    SELECT COUNT(*) INTO v_count FROM "Ticket";
    v_numero := 'TKT-' || LPAD(v_count::TEXT, 4, '0');
    NEW."numeroTicket" := v_numero;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_numero_ticket
BEFORE INSERT ON "Ticket"
FOR EACH ROW
EXECUTE FUNCTION generar_numero_ticket();

-- ============================================================
-- DATOS INICIALES
-- ============================================================

-- Categorías fijas
INSERT INTO "Categoria" ("nombreCategoria") VALUES
    ('Infraestructura Web'),
    ('Base de Datos'),
    ('Redes'),
    ('Seguridad'),
    ('Mesa de Ayuda'),
    ('Hardware'),
    ('Software'),
    ('Correo Electrónico'),
    ('Aplicaciones Empresariales');
