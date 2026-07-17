"""
Servicio de clasificación automática de tickets vía Google Gemini.

Devuelve un dict con:
    categoria   : str  (nombre de la categoría)
    area        : str  (nombre del área técnica)
    prioridad   : str  (BAJA | MEDIA | ALTA | URGENTE)
    confianza   : float (0-100)
    justificacion: str
"""

import json
import re
import logging
from dataclasses import dataclass

import google.generativeai as genai

from app.core.config import settings

logger = logging.getLogger(__name__)

# Valores de fallback cuando Gemini falla o devuelve datos inválidos
FALLBACK = {
    "categoria": "Mesa de Ayuda",
    "area": "Soporte",
    "prioridad": "BAJA",
    "confianza": 0.0,
    "justificacion": "Clasificación automática no disponible. Asignado por defecto.",
}

CATEGORIAS_VALIDAS = {
    "Infraestructura Web", "Base de Datos", "Redes", "Seguridad",
    "Mesa de Ayuda", "Hardware", "Software", "Correo Electrónico",
    "Aplicaciones Empresariales",
}

AREAS_VALIDAS = {"Redes", "Infraestructura", "Seguridad", "Base de Datos", "Desarrollo", "Soporte"}
PRIORIDADES_VALIDAS = {"BAJA", "MEDIA", "ALTA", "URGENTE"}

PROMPT_TEMPLATE = """
Eres un sistema experto en soporte técnico empresarial.
Analiza la siguiente descripción de un problema y clasifícala.

DESCRIPCIÓN DEL PROBLEMA:
\"\"\"{descripcion}\"\"\"

Categorías disponibles (elige EXACTAMENTE una):
- Infraestructura Web
- Base de Datos
- Redes
- Seguridad
- Mesa de Ayuda
- Hardware
- Software
- Correo Electrónico
- Aplicaciones Empresariales

Áreas técnicas disponibles (elige EXACTAMENTE una):
- Redes
- Infraestructura
- Seguridad
- Base de Datos
- Desarrollo
- Soporte

Prioridades disponibles (elige EXACTAMENTE una):
- BAJA   (problema menor, sin impacto en productividad)
- MEDIA  (molestia significativa, hay solución alternativa)
- ALTA   (impacto notable en productividad de varios usuarios)
- URGENTE (sistema crítico caído, impacto masivo)

Responde ÚNICAMENTE con un objeto JSON válido con esta estructura exacta:
{{
  "categoria": "<nombre de categoría>",
  "area": "<nombre de área>",
  "prioridad": "<BAJA|MEDIA|ALTA|URGENTE>",
  "confianza": <número entre 0 y 100>,
  "justificacion": "<breve explicación de tu clasificación>"
}}

NO incluyas markdown, bloques de código ni texto extra. Solo el JSON.
"""


def _extraer_json(texto: str) -> dict:
    """
    Intenta extraer un JSON válido del texto de respuesta de Gemini.
    Maneja respuestas envueltas en bloques markdown (```json ... ```).
    """
    # 1. Intento directo
    try:
        return json.loads(texto.strip())
    except json.JSONDecodeError:
        pass

    # 2. Extraer bloque de código markdown
    match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", texto, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    # 3. Buscar cualquier JSON con llaves
    match = re.search(r"\{.*\}", texto, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass

    raise ValueError(f"No se pudo extraer JSON del texto: {texto[:200]}")


def _validar_resultado(data: dict) -> dict:
    """Valida que los campos existan y pertenezcan a los valores permitidos."""
    categoria   = data.get("categoria", "Mesa de Ayuda")
    area        = data.get("area", "Soporte")
    prioridad   = str(data.get("prioridad", "BAJA")).upper()
    confianza   = float(data.get("confianza", 0.0))
    justificacion = data.get("justificacion", "")

    if categoria not in CATEGORIAS_VALIDAS:
        logger.warning("Categoría inválida recibida: %s. Usando fallback.", categoria)
        categoria = "Mesa de Ayuda"

    if area not in AREAS_VALIDAS:
        logger.warning("Área inválida recibida: %s. Usando fallback.", area)
        area = "Soporte"

    if prioridad not in PRIORIDADES_VALIDAS:
        logger.warning("Prioridad inválida recibida: %s. Usando fallback.", prioridad)
        prioridad = "BAJA"

    confianza = max(0.0, min(100.0, confianza))

    return {
        "categoria": categoria,
        "area": area,
        "prioridad": prioridad,
        "confianza": round(confianza, 2),
        "justificacion": justificacion,
    }


async def clasificar_ticket(descripcion: str) -> dict:
    """
    Llama a la API de Gemini para clasificar un ticket.
    En caso de cualquier error, devuelve valores de fallback seguros.
    """
    try:
        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel("gemini-3.1-flash-lite")

        prompt = PROMPT_TEMPLATE.format(descripcion=descripcion)
        response = await model.generate_content_async(prompt)

        texto = response.text
        logger.debug("Respuesta de Gemini: %s", texto)

        data = _extraer_json(texto)
        return _validar_resultado(data)

    except Exception as exc:
        logger.error("Error al clasificar con Gemini: %s", exc, exc_info=True)
        return FALLBACK.copy()
