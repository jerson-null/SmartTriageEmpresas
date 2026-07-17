from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.schemas import LoginRequest, LoginResponse
from app.services.services import iniciar_sesion

router = APIRouter(prefix="/login", tags=["Autenticación"])


@router.post("", response_model=LoginResponse, summary="Iniciar sesión")
async def login(data: LoginRequest, db: AsyncSession = Depends(get_db)):
    """
    Valida credenciales (nickName + password).
    Devuelve los datos del usuario y su tipo: **Empleado** o **Técnico**.
    No usa JWT; la sesión la maneja el cliente.
    """
    return await iniciar_sesion(data, db)
