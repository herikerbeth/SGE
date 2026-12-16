from typing import Annotated, Optional

from fastapi import APIRouter, Depends, Query, status
from pydantic import BeforeValidator
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.matricula import (
    MatriculaCreate,
    MatriculaResponse,
    MatriculaStatusUpdate,
    StatusMatricula,
)
from app.services.matricula_service import MatriculaService

router = APIRouter(prefix="/matriculas", tags=["Matriculas"])


def _normalize_status_query(value: object) -> object:
    if isinstance(value, str):
        return value.strip().lower()
    return value


NormalizedStatusQuery = Optional[
    Annotated[
        StatusMatricula,
        BeforeValidator(_normalize_status_query),
    ]
]


def get_matricula_service(db: Session = Depends(get_db)) -> MatriculaService:
    return MatriculaService(db)


@router.get("", response_model=list[MatriculaResponse])
def list_matriculas(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    aluno_id: Optional[int] = Query(default=None, gt=0),
    curso_id: Optional[int] = Query(default=None, gt=0),
    status_filter: NormalizedStatusQuery = Query(default=None, alias="status"),
    service: MatriculaService = Depends(get_matricula_service),
) -> list[MatriculaResponse]:
    return service.list_matriculas(
        skip=skip,
        limit=limit,
        aluno_id=aluno_id,
        curso_id=curso_id,
        status=status_filter,
    )


@router.get("/{id}", response_model=MatriculaResponse)
def get_matricula(
    id: int,
    service: MatriculaService = Depends(get_matricula_service),
) -> MatriculaResponse:
    return service.get_matricula(id)


@router.post("", response_model=MatriculaResponse, status_code=status.HTTP_201_CREATED)
def create_matricula(
    payload: MatriculaCreate,
    service: MatriculaService = Depends(get_matricula_service),
) -> MatriculaResponse:
    return service.create_matricula(payload)


@router.patch("/{id}/status", response_model=MatriculaResponse)
def update_matricula_status(
    id: int,
    payload: MatriculaStatusUpdate,
    service: MatriculaService = Depends(get_matricula_service),
) -> MatriculaResponse:
    return service.update_status(id, payload)
