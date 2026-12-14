from typing import TYPE_CHECKING, Optional

from sqlalchemy import BigInteger, CheckConstraint, Identity, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.matricula import Matricula


class Curso(Base):
    __tablename__ = "cursos"
    __table_args__ = (
        CheckConstraint("carga_horaria > 0", name="chk_cursos_carga_horaria"),
        CheckConstraint(
            "modalidade IN ('presencial', 'ead', 'hibrido')",
            name="chk_cursos_modalidade",
        ),
        CheckConstraint(
            "status IN ('ativo', 'inativo')",
            name="chk_cursos_status",
        ),
    )

    id_curso: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True,
    )
    nome_curso: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )
    descricao: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    carga_horaria: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    modalidade: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default="ativo",
    )

    matriculas: Mapped[list["Matricula"]] = relationship(
        back_populates="curso",
        passive_deletes=True,
    )