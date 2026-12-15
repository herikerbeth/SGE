from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.curso import Curso
from app.repositories.curso_repository import CursoRepository
from app.schemas.curso import CursoCreate, CursoUpdate
from app.services.exceptions import ConflictError, NotFoundError


class CursoService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = CursoRepository(db)

    def get_curso(self, curso_id: int) -> Curso:
        curso = self.repo.get_by_id(curso_id)
        if not curso:
            raise NotFoundError(f"Curso com id {curso_id} não encontrado.")
        return curso

    def list_cursos(self, skip: int = 0, limit: int = 100) -> list[Curso]:
        return self.repo.list_all(skip=skip, limit=limit)

    def create_curso(self, data: CursoCreate) -> Curso:
        try:
            return self.repo.create(data)
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError("Conflito de integridade ao cadastrar curso.") from exc

    def update_curso(self, curso_id: int, data: CursoUpdate) -> Curso:
        curso = self.get_curso(curso_id)
        try:
            return self.repo.update(curso, data)
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError("Conflito de integridade ao atualizar curso.") from exc

    def delete_curso(self, curso_id: int) -> None:
        curso = self.get_curso(curso_id)
        try:
            self.repo.delete(curso)
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(
                "Não é possível excluir o curso porque existem matrículas vinculadas."
            ) from exc