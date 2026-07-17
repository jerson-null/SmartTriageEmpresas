from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.models import Categoria
from app.schemas.schemas import CategoriaCreate, CategoriaResponse
from app.services.services import crear_categoria

router = APIRouter(prefix="/categorias", tags=["Categorías"])


@router.get("", response_model=list[CategoriaResponse], summary="Listar todas las categorías")
async def get_categorias(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Categoria).order_by(Categoria.idCategoria))
    return list(result.scalars().all())


@router.post(
    "",
    response_model=CategoriaResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear categoría",
)
async def post_crear_categoria(data: CategoriaCreate, db: AsyncSession = Depends(get_db)):
    """Crea una categoría de ticket."""
    return await crear_categoria(data, db)
