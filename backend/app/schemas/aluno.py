from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.schemas.validators import normalize_and_validate_cpf


class AlunoBase(BaseModel):
    nome_completo: str = Field(..., min_length=3, max_length=150)
    cpf: str = Field(..., min_length=11, max_length=14)
    email: Optional[EmailStr] = None
    telefone: Optional[str] = Field(default=None, max_length=20)
    data_nascimento: Optional[date] = None

    @field_validator("nome_completo")
    @classmethod
    def validate_nome_completo(cls, v: str) -> str:
        cleaned = " ".join(v.strip().split())
        if len(cleaned) < 3:
            raise ValueError("Nome completo deve ter pelo menos 3 caracteres.")
        return cleaned

    @field_validator("cpf")
    @classmethod
    def validate_cpf(cls, v: str) -> str:
        return normalize_and_validate_cpf(v)

    @field_validator("telefone")
    @classmethod
    def validate_telefone(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = v.strip()
        return cleaned or None

    @field_validator("data_nascimento")
    @classmethod
    def validate_data_nascimento(cls, v: Optional[date]) -> Optional[date]:
        if v is None:
            return None
        if v > date.today():
            raise ValueError("Data de nascimento não pode ser no futuro.")
        return v


class AlunoCreate(AlunoBase):
    data_cadastro: Optional[date] = None

    @field_validator("data_cadastro")
    @classmethod
    def validate_data_cadastro(cls, v: Optional[date]) -> Optional[date]:
        if v is not None and v > date.today():
            raise ValueError("Data de cadastro não pode ser no futuro.")
        return v


class AlunoUpdate(BaseModel):
    nome_completo: Optional[str] = Field(default=None, min_length=3, max_length=150)
    cpf: Optional[str] = Field(default=None, min_length=11, max_length=14)
    email: Optional[EmailStr] = None
    telefone: Optional[str] = Field(default=None, max_length=20)
    data_nascimento: Optional[date] = None

    @field_validator("nome_completo")
    @classmethod
    def validate_nome_completo(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = " ".join(v.strip().split())
        if len(cleaned) < 3:
            raise ValueError("Nome completo deve ter pelo menos 3 caracteres.")
        return cleaned

    @field_validator("cpf")
    @classmethod
    def validate_cpf(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        return normalize_and_validate_cpf(v)

    @field_validator("telefone")
    @classmethod
    def validate_telefone(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = v.strip()
        return cleaned or None

    @field_validator("data_nascimento")
    @classmethod
    def validate_data_nascimento(cls, v: Optional[date]) -> Optional[date]:
        if v is not None and v > date.today():
            raise ValueError("Data de nascimento não pode ser no futuro.")
        return v


class AlunoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_aluno: int
    nome_completo: str
    cpf: str
    email: Optional[str] = None
    telefone: Optional[str] = None
    data_nascimento: Optional[date] = None
    data_cadastro: date