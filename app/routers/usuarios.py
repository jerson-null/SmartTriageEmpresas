from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.schemas import UsuarioCreate, UsuarioResponse
from app.services.services import crear_usuario

router = APIRouter(prefix="/usuarios", tags=["Usuarios"])


@router.post(
    "",
    response_model=UsuarioResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear usuario",
)
async def post_crear_usuario(data: UsuarioCreate, db: AsyncSession = Depends(get_db)):
    """
    Crea un nuevo usuario.
    La contraseña se almacena como hash bcrypt; nunca en texto plano.
    Para convertir al usuario en Técnico, créale un registro en la tabla Soporte
    por separado o usa el endpoint correspondiente.
    """
    return await crear_usuario(data, db)
