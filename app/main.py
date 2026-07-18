"""
Punto de entrada principal de la aplicación FastAPI.
"""

import logging

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.routers import auth, areas, categorias, empresas, soporte, tickets, usuarios
from app.core.database import engine, Base
import app.models  # noqa: F401 — registra todos los modelos en Base.metadata



# ─────────────────────────────────────────────
# Configuración de logging
# ─────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────
# Lifespan: crea tablas al arrancar si no existen
# ─────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Inicializa la base de datos al arrancar la aplicación."""
    try:
        async with engine.begin() as conn:
            # Crear ENUMs primero (create_all los crea junto con las tablas)
            await conn.run_sync(Base.metadata.create_all)
            logger.info("Tablas de base de datos creadas/verificadas correctamente.")

            # Crear trigger para auto-numeración de tickets (idempotente)
            await conn.execute(text("""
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
            """))
            await conn.execute(text("""
                DO $$
                BEGIN
                    IF NOT EXISTS (
                        SELECT 1 FROM pg_trigger WHERE tgname = 'trg_numero_ticket'
                    ) THEN
                        CREATE TRIGGER trg_numero_ticket
                        BEFORE INSERT ON "Ticket"
                        FOR EACH ROW EXECUTE FUNCTION generar_numero_ticket();
                    END IF;
                END;
                $$;
            """))
            logger.info("Trigger de numeración de tickets verificado.")

        # Insertar datos iniciales (categorías)
        await _seed_categorias()
    except Exception as exc:
        logger.error("Error al inicializar la base de datos: %s", exc, exc_info=True)
    yield



async def _seed_categorias():
    """Inserta las categorías por defecto si la tabla está vacía."""
    from app.core.database import AsyncSessionLocal


    categorias_default = [
        "Infraestructura Web", "Base de Datos", "Redes", "Seguridad",
        "Mesa de Ayuda", "Hardware", "Software", "Correo Electrónico",
        "Aplicaciones Empresariales",
    ]
    async with AsyncSessionLocal() as session:
        result = await session.execute(text('SELECT COUNT(*) FROM "Categoria"'))
        count = result.scalar()
        if count == 0:
            for nombre in categorias_default:
                await session.execute(
                    text('INSERT INTO "Categoria" ("nombreCategoria") VALUES (:nombre)'),
                    {"nombre": nombre},
                )
            await session.commit()
            logger.info("Categorías iniciales insertadas (%d).", len(categorias_default))


# ─────────────────────────────────────────────
# Instancia FastAPI
# ─────────────────────────────────────────────
app = FastAPI(
    lifespan=lifespan,
    title="Help Desk Empresarial API",
    description=(
        "API REST para sistema de mesa de ayuda con clasificación automática "
        "de tickets mediante Google Gemini. "
        "Incluye gestión de empresas, áreas, usuarios, técnicos y tickets."
    ),
    version="1.0.0",
    contact={
        "name": "Equipo de Desarrollo",
        "email": "dev@empresa.com",
    },
    license_info={"name": "MIT"},
)

# ─────────────────────────────────────────────
# CORS
# ─────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────
# Manejador global de excepciones no capturadas
# ─────────────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error("Error no controlado en %s: %s", request.url, exc, exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Error interno del servidor. Contacte al administrador."},
    )

# ─────────────────────────────────────────────
# Registro de routers
# ─────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(empresas.router)
app.include_router(areas.router)
app.include_router(categorias.router)
app.include_router(usuarios.router)
app.include_router(soporte.router)
app.include_router(tickets.router)


@app.get("/", tags=["Health"], summary="Health check")
async def root():
    """Verifica que el servidor esté en línea."""
    return {"status": "ok", "app": "Help Desk Empresarial API v1.0.0"}
