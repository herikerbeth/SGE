from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.curso import CursoCreate, CursoResponse, CursoUpdate
from app.services.curso_service import CursoService

router = APIRouter(prefix="/cursos", tags=["Cursos"])


def get_curso_service(db: Session = Depends(get_db)) -> CursoService:
    return CursoService(db)


@router.get("", response_model=list[CursoResponse])
def list_cursos(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    service: CursoService = Depends(get_curso_service),
) -> list[CursoResponse]:
    return service.list_cursos(skip=skip, limit=limit)


@router.get("/{id}", response_model=CursoResponse)
def get_curso(
    id: int,
    service: CursoService = Depends(get_curso_service),
) -> CursoResponse:
    return service.get_curso(id)


@router.post("", response_model=CursoResponse, status_code=status.HTTP_201_CREATED)
def create_curso(
    payload: CursoCreate,
    service: CursoService = Depends(get_curso_service),
) -> CursoResponse:
    return service.create_curso(payload)


@router.patch("/{id}", response_model=CursoResponse)
def update_curso(
    id: int,
    payload: CursoUpdate,
    service: CursoService = Depends(get_curso_service),
) -> CursoResponse:
    return service.update_curso(id, payload)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_curso(
    id: int,
    service: CursoService = Depends(get_curso_service),
) -> None:
    service.delete_curso(id)
