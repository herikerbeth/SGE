from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.aluno import AlunoCreate, AlunoResponse, AlunoUpdate
from app.services.aluno_service import AlunoService

router = APIRouter(prefix="/alunos", tags=["Alunos"])


def get_aluno_service(db: Session = Depends(get_db)) -> AlunoService:
    return AlunoService(db)


@router.get("", response_model=list[AlunoResponse])
def list_alunos(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    service: AlunoService = Depends(get_aluno_service),
) -> list[AlunoResponse]:
    return service.list_alunos(skip=skip, limit=limit)


@router.get("/{id}", response_model=AlunoResponse)
def get_aluno(
    id: int,
    service: AlunoService = Depends(get_aluno_service),
) -> AlunoResponse:
    return service.get_aluno(id)


@router.post("", response_model=AlunoResponse, status_code=status.HTTP_201_CREATED)
def create_aluno(
    payload: AlunoCreate,
    service: AlunoService = Depends(get_aluno_service),
) -> AlunoResponse:
    return service.create_aluno(payload)


@router.patch("/{id}", response_model=AlunoResponse)
def update_aluno(
    id: int,
    payload: AlunoUpdate,
    service: AlunoService = Depends(get_aluno_service),
) -> AlunoResponse:
    return service.update_aluno(id, payload)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_aluno(
    id: int,
    service: AlunoService = Depends(get_aluno_service),
) -> None:
    service.delete_aluno(id)
