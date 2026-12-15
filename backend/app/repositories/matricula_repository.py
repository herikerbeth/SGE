from typing import Optional

from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.models.matricula import Matricula
from app.schemas.matricula import MatriculaCreate


class MatriculaRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, matricula_id: int) -> Optional[Matricula]:
        return self.db.get(Matricula, matricula_id)

    def get_ativa_by_aluno_and_curso(
        self, aluno_id: int, curso_id: int
    ) -> Optional[Matricula]:
        stmt = select(Matricula).where(
            and_(
                Matricula.id_aluno == aluno_id,
                Matricula.id_curso == curso_id,
                Matricula.status == "ativa",
            )
        )
        return self.db.scalar(stmt)

    def list_all(
        self,
        skip: int = 0,
        limit: int = 100,
        aluno_id: Optional[int] = None,
        curso_id: Optional[int] = None,
        status: Optional[str] = None,
    ) -> list[Matricula]:
        stmt = select(Matricula)
        if aluno_id is not None:
            stmt = stmt.where(Matricula.id_aluno == aluno_id)
        if curso_id is not None:
            stmt = stmt.where(Matricula.id_curso == curso_id)
        if status is not None:
            stmt = stmt.where(Matricula.status == status)

        stmt = stmt.order_by(Matricula.id_matricula).offset(skip).limit(limit)
        return list(self.db.scalars(stmt).all())

    def create(self, data: MatriculaCreate) -> Matricula:
        payload = data.model_dump(exclude_none=True)
        matricula = Matricula(**payload)
        self.db.add(matricula)
        self.db.commit()
        self.db.refresh(matricula)
        return matricula

    def update_status(self, matricula: Matricula, status: str) -> Matricula:
        matricula.status = status
        self.db.add(matricula)
        self.db.commit()
        self.db.refresh(matricula)
        return matricula