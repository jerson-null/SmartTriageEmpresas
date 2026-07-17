from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.schemas import EmpresaCreate, EmpresaResponse
from app.services.services import crear_empresa

router = APIRouter(prefix="/empresas", tags=["Empresas"])


@router.post(
    "",
    response_model=EmpresaResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear empresa",
)
async def post_crear_empresa(data: EmpresaCreate, db: AsyncSession = Depends(get_db)):
    """Registra una nueva empresa en el sistema."""
    return await crear_empresa(data, db)
