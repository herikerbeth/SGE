from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.aluno import Aluno
from app.schemas.aluno import AlunoCreate, AlunoUpdate


class AlunoRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, aluno_id: int) -> Optional[Aluno]:
        return self.db.get(Aluno, aluno_id)

    def get_by_cpf(self, cpf: str) -> Optional[Aluno]:
        stmt = select(Aluno).where(Aluno.cpf == cpf)
        return self.db.scalar(stmt)

    def list_all(self, skip: int = 0, limit: int = 100) -> list[Aluno]:
        stmt = select(Aluno).order_by(Aluno.id_aluno).offset(skip).limit(limit)
        return list(self.db.scalars(stmt).all())

    def create(self, data: AlunoCreate) -> Aluno:
        payload = data.model_dump(exclude_none=True)
        aluno = Aluno(**payload)
        self.db.add(aluno)
        self.db.commit()
        self.db.refresh(aluno)
        return aluno

    def update(self, aluno: Aluno, data: AlunoUpdate) -> Aluno:
        updates = data.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(aluno, field, value)
        self.db.add(aluno)
        self.db.commit()
        self.db.refresh(aluno)
        return aluno

    def delete(self, aluno: Aluno) -> None:
        self.db.delete(aluno)
        self.db.commit()