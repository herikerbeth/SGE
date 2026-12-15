import pytest

from app.schemas.aluno import AlunoCreate
from app.schemas.curso import CursoCreate
from app.schemas.matricula import MatriculaCreate, MatriculaStatusUpdate
from app.services.aluno_service import AlunoService
from app.services.curso_service import CursoService
from app.services.exceptions import ConflictError, NotFoundError
from app.services.matricula_service import MatriculaService
from tests.test_aluno_service import _valid_cpf


def _setup_aluno_e_curso(db_session, seed: int = 20, status_curso: str = "ativo"):
    aluno = AlunoService(db_session).create_aluno(
        AlunoCreate(nome_completo=f"Aluno {seed}", cpf=_valid_cpf(seed))
    )
    curso = CursoService(db_session).create_curso(
        CursoCreate(
            nome_curso=f"Curso {seed}",
            carga_horaria=40,
            modalidade="ead",
            status=status_curso,
        )
    )
    return aluno, curso


def test_create_matricula_missing_entities_raises_not_found(db_session):
    service = MatriculaService(db_session)
    with pytest.raises(NotFoundError):
        service.create_matricula(MatriculaCreate(id_aluno=999, id_curso=999))


def test_create_matricula_ativa_in_inactive_curso_raises_conflict(db_session):
    aluno, curso = _setup_aluno_e_curso(db_session, seed=21, status_curso="inativo")
    service = MatriculaService(db_session)

    with pytest.raises(ConflictError):
        service.create_matricula(
            MatriculaCreate(id_aluno=aluno.id_aluno, id_curso=curso.id_curso, status="ativa")
        )


def test_duplicate_active_matricula_raises_conflict(db_session):
    aluno, curso = _setup_aluno_e_curso(db_session, seed=22)
    service = MatriculaService(db_session)

    service.create_matricula(
        MatriculaCreate(id_aluno=aluno.id_aluno, id_curso=curso.id_curso)
    )

    with pytest.raises(ConflictError):
        service.create_matricula(
            MatriculaCreate(id_aluno=aluno.id_aluno, id_curso=curso.id_curso)
        )


def test_reenroll_allowed_after_cancelada_or_concluida(db_session):
    aluno, curso = _setup_aluno_e_curso(db_session, seed=23)
    service = MatriculaService(db_session)

    m1 = service.create_matricula(
        MatriculaCreate(id_aluno=aluno.id_aluno, id_curso=curso.id_curso)
    )
    service.update_status(m1.id_matricula, MatriculaStatusUpdate(status="cancelada"))

    m2 = service.create_matricula(
        MatriculaCreate(id_aluno=aluno.id_aluno, id_curso=curso.id_curso, status="ativa")
    )
    assert m2.id_matricula != m1.id_matricula
    assert m2.status == "ativa"