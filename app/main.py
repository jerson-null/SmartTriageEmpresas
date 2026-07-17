"""
Punto de entrada principal de la aplicación FastAPI.
"""

import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.routers import auth, areas, categorias, empresas, soporte, tickets, usuarios

# ─────────────────────────────────────────────
# Configuración de logging
# ─────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────
# Instancia FastAPI
# ─────────────────────────────────────────────
app = FastAPI(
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
# CORS (ajusta origins según tu frontend)
# ─────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # En producción: lista tus dominios reales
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
