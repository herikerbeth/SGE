import pytest

from app.schemas.aluno import AlunoCreate, AlunoUpdate
from app.schemas.curso import CursoCreate
from app.schemas.matricula import MatriculaCreate
from app.services.aluno_service import AlunoService
from app.services.curso_service import CursoService
from app.services.exceptions import ConflictError, NotFoundError
from app.services.matricula_service import MatriculaService


def _valid_cpf(seed: int = 1) -> str:
    # Base de 9 dígitos variados e cálculo oficial dos 2 dígitos verificadores
    base = f"{seed:09d}"
    digits = [int(c) for c in base]

    s1 = sum(digits[i] * (10 - i) for i in range(9))
    d1 = 0 if (s1 * 10) % 11 == 10 else (s1 * 10) % 11
    digits.append(d1)

    s2 = sum(digits[i] * (11 - i) for i in range(10))
    d2 = 0 if (s2 * 10) % 11 == 10 else (s2 * 10) % 11
    digits.append(d2)

    return "".join(str(d) for d in digits)


def test_create_and_get_aluno(db_session):
    service = AlunoService(db_session)
    cpf = _valid_cpf(1)
    formatted_cpf = f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"

    created = service.create_aluno(
        AlunoCreate(
            nome_completo="Ana Maria Silva",
            cpf=formatted_cpf,
            email="ana@exemplo.com",
        )
    )

    assert created.id_aluno is not None
    assert created.cpf == cpf
    assert created.nome_completo == "Ana Maria Silva"

    fetched = service.get_aluno(created.id_aluno)
    assert fetched.id_aluno == created.id_aluno


def test_create_aluno_duplicate_cpf_raises_conflict(db_session):
    service = AlunoService(db_session)
    cpf = _valid_cpf(2)

    service.create_aluno(AlunoCreate(nome_completo="Aluno Um", cpf=cpf))

    with pytest.raises(ConflictError):
        service.create_aluno(AlunoCreate(nome_completo="Aluno Dois", cpf=cpf))


def test_get_nonexistent_aluno_raises_not_found(db_session):
    service = AlunoService(db_session)
    with pytest.raises(NotFoundError):
        service.get_aluno(999999)


def test_update_aluno_and_conflict_on_duplicate_cpf(db_session):
    service = AlunoService(db_session)
    cpf1 = _valid_cpf(3)
    cpf2 = _valid_cpf(4)

    a1 = service.create_aluno(AlunoCreate(nome_completo="Aluno A", cpf=cpf1))
    a2 = service.create_aluno(AlunoCreate(nome_completo="Aluno B", cpf=cpf2))

    updated = service.update_aluno(a1.id_aluno, AlunoUpdate(nome_completo="Aluno A Atualizado"))
    assert updated.nome_completo == "Aluno A Atualizado"

    with pytest.raises(ConflictError):
        service.update_aluno(a2.id_aluno, AlunoUpdate(cpf=cpf1))


def test_delete_aluno_with_matricula_raises_conflict(db_session):
    aluno_service = AlunoService(db_session)
    curso_service = CursoService(db_session)
    matricula_service = MatriculaService(db_session)

    aluno = aluno_service.create_aluno(
        AlunoCreate(nome_completo="Aluno Matriculado", cpf=_valid_cpf(5))
    )
    curso = curso_service.create_curso(
        CursoCreate(nome_curso="Python Backend", carga_horaria=60, modalidade="ead")
    )
    matricula_service.create_matricula(
        MatriculaCreate(id_aluno=aluno.id_aluno, id_curso=curso.id_curso)
    )

    with pytest.raises(ConflictError):
        aluno_service.delete_aluno(aluno.id_aluno)