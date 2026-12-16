from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient

from app.core.database import get_db
from app.main import app
from tests.test_aluno_service import _valid_cpf


@pytest.fixture()
def client(db_session) -> Generator[TestClient, None, None]:
    def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


def test_health_check(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_alunos_crud_and_errors(client: TestClient) -> None:
    cpf1 = _valid_cpf(101)
    cpf2 = _valid_cpf(102)

    create_resp = client.post(
        "/alunos",
        json={
            "nome_completo": "Maria Clara",
            "cpf": f"{cpf1[:3]}.{cpf1[3:6]}.{cpf1[6:9]}-{cpf1[9:]}",
            "email": "maria@exemplo.com",
        },
    )
    assert create_resp.status_code == 201
    aluno1 = create_resp.json()
    assert aluno1["cpf"] == cpf1
    aluno1_id = aluno1["id_aluno"]

    dup_resp = client.post(
        "/alunos",
        json={"nome_completo": "Outra Maria", "cpf": cpf1},
    )
    assert dup_resp.status_code == 409
    assert "detail" in dup_resp.json()

    list_resp = client.get("/alunos")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1

    get_resp = client.get(f"/alunos/{aluno1_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["id_aluno"] == aluno1_id

    patch_resp = client.patch(
        f"/alunos/{aluno1_id}",
        json={"nome_completo": "Maria Clara Souza"},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["nome_completo"] == "Maria Clara Souza"

    aluno2 = client.post(
        "/alunos",
        json={"nome_completo": "Joao Pedro", "cpf": cpf2},
    ).json()

    conflict_patch = client.patch(
        f"/alunos/{aluno2['id_aluno']}",
        json={"cpf": cpf1},
    )
    assert conflict_patch.status_code == 409

    delete_resp = client.delete(f"/alunos/{aluno2['id_aluno']}")
    assert delete_resp.status_code == 204

    not_found_resp = client.get(f"/alunos/{aluno2['id_aluno']}")
    assert not_found_resp.status_code == 404
    assert "detail" in not_found_resp.json()


def test_cursos_crud_and_not_found(client: TestClient) -> None:
    create_resp = client.post(
        "/cursos",
        json={
            "nome_curso": "Arquitetura de Software",
            "descricao": "Boas práticas",
            "carga_horaria": 60,
            "modalidade": "EAD",
        },
    )
    assert create_resp.status_code == 201
    curso = create_resp.json()
    curso_id = curso["id_curso"]
    assert curso["modalidade"] == "ead"
    assert curso["status"] == "ativo"

    list_resp = client.get("/cursos")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1

    get_resp = client.get(f"/cursos/{curso_id}")
    assert get_resp.status_code == 200

    patch_resp = client.patch(f"/cursos/{curso_id}", json={"carga_horaria": 80})
    assert patch_resp.status_code == 200
    assert patch_resp.json()["carga_horaria"] == 80

    delete_resp = client.delete(f"/cursos/{curso_id}")
    assert delete_resp.status_code == 204

    missing_resp = client.get(f"/cursos/{curso_id}")
    assert missing_resp.status_code == 404


def test_matriculas_flow_filters_and_conflicts(client: TestClient) -> None:
    aluno1 = client.post(
        "/alunos", json={"nome_completo": "Aluno Um", "cpf": _valid_cpf(201)}
    ).json()
    aluno2 = client.post(
        "/alunos", json={"nome_completo": "Aluno Dois", "cpf": _valid_cpf(202)}
    ).json()
    curso_ativo = client.post(
        "/cursos",
        json={"nome_curso": "Python", "carga_horaria": 40, "modalidade": "presencial"},
    ).json()
    curso_inativo = client.post(
        "/cursos",
        json={
            "nome_curso": "Cobol",
            "carga_horaria": 40,
            "modalidade": "ead",
            "status": "inativo",
        },
    ).json()

    # Missing entity -> 404
    missing_entity = client.post(
        "/matriculas",
        json={"id_aluno": 999999, "id_curso": curso_ativo["id_curso"]},
    )
    assert missing_entity.status_code == 404

    # Active enrollment on inactive course -> 409
    inactive_course_resp = client.post(
        "/matriculas",
        json={
            "id_aluno": aluno1["id_aluno"],
            "id_curso": curso_inativo["id_curso"],
            "status": "ativa",
        },
    )
    assert inactive_course_resp.status_code == 409

    # Create active enrollment -> 201
    m1_resp = client.post(
        "/matriculas",
        json={
            "id_aluno": aluno1["id_aluno"],
            "id_curso": curso_ativo["id_curso"],
        },
    )
    assert m1_resp.status_code == 201
    m1 = m1_resp.json()

    # Duplicate active enrollment -> 409
    dup_resp = client.post(
        "/matriculas",
        json={
            "id_aluno": aluno1["id_aluno"],
            "id_curso": curso_ativo["id_curso"],
        },
    )
    assert dup_resp.status_code == 409

    # Create second enrollment for aluno2
    m2 = client.post(
        "/matriculas",
        json={
            "id_aluno": aluno2["id_aluno"],
            "id_curso": curso_ativo["id_curso"],
        },
    ).json()

    # Update status of m1 to cancelada
    patch_status = client.patch(
        f"/matriculas/{m1['id_matricula']}/status",
        json={"status": "cancelada"},
    )
    assert patch_status.status_code == 200
    assert patch_status.json()["status"] == "cancelada"

    # Get by id
    get_m1 = client.get(f"/matriculas/{m1['id_matricula']}")
    assert get_m1.status_code == 200
    assert get_m1.json()["status"] == "cancelada"

    # Filter by aluno_id, curso_id, and status
    by_aluno = client.get("/matriculas", params={"aluno_id": aluno1["id_aluno"]})
    assert by_aluno.status_code == 200
    assert [m["id_matricula"] for m in by_aluno.json()] == [m1["id_matricula"]]

    by_curso_ativa = client.get(
        "/matriculas",
        params={"curso_id": curso_ativo["id_curso"], "status": "ATIVA"},
    )
    assert by_curso_ativa.status_code == 200
    assert [m["id_matricula"] for m in by_curso_ativa.json()] == [m2["id_matricula"]]

    invalid_status = client.get("/matriculas", params={"status": "invalido"})
    assert invalid_status.status_code == 422

    missing_matricula_patch = client.patch(
        "/matriculas/999999/status",
        json={"status": "cancelada"},
    )
    assert missing_matricula_patch.status_code == 404

    # Deleting aluno or curso with enrollment -> 409
    assert client.delete(f"/alunos/{aluno1['id_aluno']}").status_code == 409
    assert client.delete(f"/cursos/{curso_ativo['id_curso']}").status_code == 409
