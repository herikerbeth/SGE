from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

StatusMatricula = Literal["ativa", "cancelada", "concluida"]


class MatriculaCreate(BaseModel):
    id_aluno: int = Field(..., gt=0)
    id_curso: int = Field(..., gt=0)
    data_matricula: Optional[date] = None
    status: StatusMatricula = "ativa"

    @field_validator("data_matricula")
    @classmethod
    def validate_data_matricula(cls, v: Optional[date]) -> Optional[date]:
        if v is not None and v > date.today():
            raise ValueError("Data de matrícula não pode ser no futuro.")
        return v

    @field_validator("status", mode="before")
    @classmethod
    def normalize_status(cls, v: object) -> object:
        if isinstance(v, str):
            return v.strip().lower()
        return v


class MatriculaStatusUpdate(BaseModel):
    status: StatusMatricula

    @field_validator("status", mode="before")
    @classmethod
    def normalize_status(cls, v: object) -> object:
        if isinstance(v, str):
            return v.strip().lower()
        return v


class MatriculaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_matricula: int
    id_aluno: int
    id_curso: int
    data_matricula: date
    status: str