from app.schemas.aluno import AlunoCreate, AlunoResponse, AlunoUpdate
from app.schemas.curso import CursoCreate, CursoResponse, CursoUpdate
from app.schemas.matricula import (
    MatriculaCreate,
    MatriculaResponse,
    MatriculaStatusUpdate,
)

__all__ = [
    "AlunoCreate",
    "AlunoUpdate",
    "AlunoResponse",
    "CursoCreate",
    "CursoUpdate",
    "CursoResponse",
    "MatriculaCreate",
    "MatriculaStatusUpdate",
    "MatriculaResponse",
]