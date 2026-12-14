from datetime import date
from typing import TYPE_CHECKING, Optional

from sqlalchemy import BigInteger, CHAR, CheckConstraint, Date, Identity, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.matricula import Matricula


class Aluno(Base):
    __tablename__ = "alunos"
    __table_args__ = (
        UniqueConstraint("cpf", name="uq_alunos_cpf"),
        CheckConstraint("cpf ~ '^[0-9]{11}$'", name="chk_alunos_cpf_formato"),
    )

    id_aluno: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True,
    )
    nome_completo: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )
    cpf: Mapped[str] = mapped_column(
        CHAR(11),
        nullable=False,
    )
    email: Mapped[Optional[str]] = mapped_column(
        String(150),
        nullable=True,
    )
    telefone: Mapped[Optional[str]] = mapped_column(
        String(20),
        nullable=True,
    )
    data_nascimento: Mapped[Optional[date]] = mapped_column(
        Date,
        nullable=True,
    )
    data_cadastro: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        server_default=func.current_date(),
    )

    matriculas: Mapped[list["Matricula"]] = relationship(
        back_populates="aluno",
        passive_deletes=True,
    )