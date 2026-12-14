from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

ModalidadeCurso = Literal["presencial", "ead", "hibrido"]
StatusCurso = Literal["ativo", "inativo"]


class CursoBase(BaseModel):
    nome_curso: str = Field(..., min_length=2, max_length=150)
    descricao: Optional[str] = None
    carga_horaria: int = Field(..., gt=0)
    modalidade: ModalidadeCurso
    status: StatusCurso = "ativo"

    @field_validator("nome_curso")
    @classmethod
    def validate_nome_curso(cls, v: str) -> str:
        cleaned = " ".join(v.strip().split())
        if len(cleaned) < 2:
            raise ValueError("Nome do curso deve ter pelo menos 2 caracteres.")
        return cleaned

    @field_validator("modalidade", mode="before")
    @classmethod
    def normalize_modalidade(cls, v: object) -> object:
        if isinstance(v, str):
            return v.strip().lower()
        return v

    @field_validator("status", mode="before")
    @classmethod
    def normalize_status(cls, v: object) -> object:
        if isinstance(v, str):
            return v.strip().lower()
        return v


class CursoCreate(CursoBase):
    pass


class CursoUpdate(BaseModel):
    nome_curso: Optional[str] = Field(default=None, min_length=2, max_length=150)
    descricao: Optional[str] = None
    carga_horaria: Optional[int] = Field(default=None, gt=0)
    modalidade: Optional[ModalidadeCurso] = None
    status: Optional[StatusCurso] = None

    @field_validator("nome_curso")
    @classmethod
    def validate_nome_curso(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = " ".join(v.strip().split())
        if len(cleaned) < 2:
            raise ValueError("Nome do curso deve ter pelo menos 2 caracteres.")
        return cleaned

    @field_validator("modalidade", mode="before")
    @classmethod
    def normalize_modalidade(cls, v: object) -> object:
        if isinstance(v, str):
            return v.strip().lower()
        return v

    @field_validator("status", mode="before")
    @classmethod
    def normalize_status(cls, v: object) -> object:
        if isinstance(v, str):
            return v.strip().lower()
        return v


class CursoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_curso: int
    nome_curso: str
    descricao: Optional[str] = None
    carga_horaria: int
    modalidade: str
    status: str