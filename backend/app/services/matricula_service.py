from typing import Optional

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.matricula import Matricula
from app.repositories.aluno_repository import AlunoRepository
from app.repositories.curso_repository import CursoRepository
from app.repositories.matricula_repository import MatriculaRepository
from app.schemas.matricula import MatriculaCreate, MatriculaStatusUpdate
from app.services.exceptions import ConflictError, NotFoundError


class MatriculaService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.matricula_repo = MatriculaRepository(db)
        self.aluno_repo = AlunoRepository(db)
        self.curso_repo = CursoRepository(db)

    def get_matricula(self, matricula_id: int) -> Matricula:
        matricula = self.matricula_repo.get_by_id(matricula_id)
        if not matricula:
            raise NotFoundError(f"Matrícula com id {matricula_id} não encontrada.")
        return matricula

    def list_matriculas(
        self,
        skip: int = 0,
        limit: int = 100,
        aluno_id: Optional[int] = None,
        curso_id: Optional[int] = None,
        status: Optional[str] = None,
    ) -> list[Matricula]:
        return self.matricula_repo.list_all(
            skip=skip,
            limit=limit,
            aluno_id=aluno_id,
            curso_id=curso_id,
            status=status,
        )

    def create_matricula(self, data: MatriculaCreate) -> Matricula:
        aluno = self.aluno_repo.get_by_id(data.id_aluno)
        if not aluno:
            raise NotFoundError(f"Aluno com id {data.id_aluno} não encontrado.")

        curso = self.curso_repo.get_by_id(data.id_curso)
        if not curso:
            raise NotFoundError(f"Curso com id {data.id_curso} não encontrado.")

        if data.status == "ativa":
            if curso.status != "ativo":
                raise ConflictError(
                    "Não é possível criar matrícula ativa em um curso inativo."
                )
            existing_ativa = self.matricula_repo.get_ativa_by_aluno_and_curso(
                aluno_id=data.id_aluno,
                curso_id=data.id_curso,
            )
            if existing_ativa:
                raise ConflictError(
                    "Aluno já possui matrícula ativa neste curso."
                )

        try:
            return self.matricula_repo.create(data)
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(
                "Conflito de integridade ao registrar matrícula (possível matrícula ativa duplicada)."
            ) from exc

    def update_status(
        self, matricula_id: int, data: MatriculaStatusUpdate
    ) -> Matricula:
        matricula = self.get_matricula(matricula_id)

        if data.status == "ativa" and matricula.status != "ativa":
            curso = self.curso_repo.get_by_id(matricula.id_curso)
            if curso and curso.status != "ativo":
                raise ConflictError(
                    "Não é possível reativar matrícula em um curso inativo."
                )
            existing_ativa = self.matricula_repo.get_ativa_by_aluno_and_curso(
                aluno_id=matricula.id_aluno,
                curso_id=matricula.id_curso,
            )
            if existing_ativa and existing_ativa.id_matricula != matricula.id_matricula:
                raise ConflictError(
                    "Aluno já possui outra matrícula ativa neste curso."
                )

        try:
            return self.matricula_repo.update_status(matricula, data.status)
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(
                "Conflito de integridade ao atualizar status da matrícula."
            ) from exc