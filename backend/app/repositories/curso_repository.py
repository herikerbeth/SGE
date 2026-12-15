from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.curso import Curso
from app.schemas.curso import CursoCreate, CursoUpdate


class CursoRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, curso_id: int) -> Optional[Curso]:
        return self.db.get(Curso, curso_id)

    def list_all(self, skip: int = 0, limit: int = 100) -> list[Curso]:
        stmt = select(Curso).order_by(Curso.id_curso).offset(skip).limit(limit)
        return list(self.db.scalars(stmt).all())

    def create(self, data: CursoCreate) -> Curso:
        payload = data.model_dump()
        curso = Curso(**payload)
        self.db.add(curso)
        self.db.commit()
        self.db.refresh(curso)
        return curso

    def update(self, curso: Curso, data: CursoUpdate) -> Curso:
        updates = data.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(curso, field, value)
        self.db.add(curso)
        self.db.commit()
        self.db.refresh(curso)
        return curso

    def delete(self, curso: Curso) -> None:
        self.db.delete(curso)
        self.db.commit()