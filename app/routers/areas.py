from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.models import Area
from app.schemas.schemas import AreaCreate, AreaResponse
from app.services.services import crear_area

router = APIRouter(prefix="/areas", tags=["Áreas"])


@router.get("", response_model=list[AreaResponse], summary="Listar todas las áreas")
async def get_areas(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Area).order_by(Area.idArea))
    return list(result.scalars().all())


@router.post(
    "",
    response_model=AreaResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear área",
)
async def post_crear_area(data: AreaCreate, db: AsyncSession = Depends(get_db)):
    """Crea un área dentro de una empresa existente."""
    return await crear_area(data, db)
