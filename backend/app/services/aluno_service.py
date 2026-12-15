from typing import Optional

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.aluno import Aluno
from app.repositories.aluno_repository import AlunoRepository
from app.schemas.aluno import AlunoCreate, AlunoUpdate
from app.services.exceptions import ConflictError, NotFoundError


class AlunoService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = AlunoRepository(db)

    def get_aluno(self, aluno_id: int) -> Aluno:
        aluno = self.repo.get_by_id(aluno_id)
        if not aluno:
            raise NotFoundError(f"Aluno com id {aluno_id} não encontrado.")
        return aluno

    def list_alunos(self, skip: int = 0, limit: int = 100) -> list[Aluno]:
        return self.repo.list_all(skip=skip, limit=limit)

    def create_aluno(self, data: AlunoCreate) -> Aluno:
        if self.repo.get_by_cpf(data.cpf):
            raise ConflictError(f"Já existe um aluno cadastrado com o CPF {data.cpf}.")

        try:
            return self.repo.create(data)
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError("Conflito de integridade ao cadastrar aluno.") from exc

    def update_aluno(self, aluno_id: int, data: AlunoUpdate) -> Aluno:
        aluno = self.get_aluno(aluno_id)

        if data.cpf is not None and data.cpf != aluno.cpf:
            existing = self.repo.get_by_cpf(data.cpf)
            if existing and existing.id_aluno != aluno_id:
                raise ConflictError(f"CPF {data.cpf} já está em uso por outro aluno.")

        try:
            return self.repo.update(aluno, data)
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError("Conflito de integridade ao atualizar aluno.") from exc

    def delete_aluno(self, aluno_id: int) -> None:
        aluno = self.get_aluno(aluno_id)
        try:
            self.repo.delete(aluno)
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(
                "Não é possível excluir o aluno porque existem matrículas vinculadas."
            ) from exc