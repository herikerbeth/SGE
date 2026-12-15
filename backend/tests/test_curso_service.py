import pytest

from app.schemas.aluno import AlunoCreate
from app.schemas.curso import CursoCreate, CursoUpdate
from app.schemas.matricula import MatriculaCreate
from app.services.aluno_service import AlunoService
from app.services.curso_service import CursoService
from app.services.exceptions import ConflictError, NotFoundError
from app.services.matricula_service import MatriculaService
from tests.test_aluno_service import _valid_cpf


def test_create_list_update_delete_curso(db_session):
    service = CursoService(db_session)

    curso = service.create_curso(
        CursoCreate(
            nome_curso="Modelagem de Sistemas",
            descricao="UML e análise de requisitos",
            carga_horaria=40,
            modalidade="hibrido",
        )
    )
    assert curso.id_curso is not None
    assert curso.status == "ativo"

    cursos = service.list_cursos()
    assert len(cursos) == 1

    updated = service.update_curso(curso.id_curso, CursoUpdate(carga_horaria=50))
    assert updated.carga_horaria == 50

    service.delete_curso(curso.id_curso)
    with pytest.raises(NotFoundError):
        service.get_curso(curso.id_curso)


def test_delete_curso_with_matricula_raises_conflict(db_session):
    aluno_service = AlunoService(db_session)
    curso_service = CursoService(db_session)
    matricula_service = MatriculaService(db_session)

    aluno = aluno_service.create_aluno(
        AlunoCreate(nome_completo="Aluno Teste", cpf=_valid_cpf(10))
    )
    curso = curso_service.create_curso(
        CursoCreate(nome_curso="Compiladores", carga_horaria=80, modalidade="presencial")
    )
    matricula_service.create_matricula(
        MatriculaCreate(id_aluno=aluno.id_aluno, id_curso=curso.id_curso)
    )

    with pytest.raises(ConflictError):
        curso_service.delete_curso(curso.id_curso)