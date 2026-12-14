from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Date,
    ForeignKey,
    Identity,
    Index,
    String,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.aluno import Aluno
    from app.models.curso import Curso


class Matricula(Base):
    __tablename__ = "matriculas"
    __table_args__ = (
        CheckConstraint(
            "status IN ('ativa', 'cancelada', 'concluida')",
            name="chk_matriculas_status",
        ),
        Index(
            "uq_matriculas_ativa_aluno_curso",
            "id_aluno",
            "id_curso",
            unique=True,
            postgresql_where=text("status = 'ativa'"),
        ),
    )

    id_matricula: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True,
    )
    id_aluno: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "alunos.id_aluno",
            name="fk_matriculas_aluno",
            ondelete="RESTRICT",
            onupdate="CASCADE",
        ),
        nullable=False,
    )
    id_curso: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "cursos.id_curso",
            name="fk_matriculas_curso",
            ondelete="RESTRICT",
            onupdate="CASCADE",
        ),
        nullable=False,
    )
    data_matricula: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        server_default=func.current_date(),
    )
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default="ativa",
    )

    aluno: Mapped["Aluno"] = relationship(back_populates="matriculas")
    curso: Mapped["Curso"] = relationship(back_populates="matriculas")