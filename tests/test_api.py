import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client():
    with TestClient(create_app()) as http:
        yield http


def test_jornada_criar_consultar_atualizar_e_listar(client):
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/tarefas").json() == []

    criado = client.post("/tarefas", json={"titulo": "Revisar currículo"})
    assert criado.status_code == 201
    assert criado.json() == {"id": 1, "titulo": "Revisar currículo", "concluida": False}
    assert client.get("/tarefas/1").json() == criado.json()

    alterado = client.put("/tarefas/1", json={"titulo": "Currículo revisado", "concluida": True})
    assert alterado.status_code == 200
    assert alterado.json() == {"id": 1, "titulo": "Currículo revisado", "concluida": True}
    assert client.get("/tarefas/1").json() == alterado.json()
    assert client.get("/tarefas").json() == [alterado.json()]


def test_ids_incrementam_e_put_nao_afeta_outras_tarefas(client):
    primeira = client.post("/tarefas", json={"titulo": "Primeira"}).json()
    segunda = client.post("/tarefas", json={"titulo": "  Segunda  "}).json()
    client.put("/tarefas/1", json={"titulo": "Primeira concluída", "concluida": True})
    terceira = client.post("/tarefas", json={"titulo": "Terceira"}).json()
    assert [primeira["id"], segunda["id"], terceira["id"]] == [1, 2, 3]
    assert client.get("/tarefas/2").json() == segunda
    assert segunda["titulo"] == "  Segunda  "
    assert len(client.get("/tarefas").json()) == 3


@pytest.mark.parametrize("method,kwargs", [
    ("get", {}),
    ("put", {"json": {"titulo": "Ausente", "concluida": True}}),
])
def test_id_inexistente_retorna_404_sem_criar_tarefa(client, method, kwargs):
    resposta = getattr(client, method)("/tarefas/999", **kwargs)
    assert resposta.status_code == 404
    assert resposta.json() == {"detail": "Tarefa não encontrada"}
    assert client.get("/tarefas").json() == []


@pytest.mark.parametrize("payload", [{}, {"titulo": None}, {"titulo": 42}])
def test_post_invalido_nao_consume_id(client, payload):
    assert client.post("/tarefas", json=payload).status_code == 422
    assert client.get("/tarefas").json() == []
    assert client.post("/tarefas", json={"titulo": "Válida"}).json()["id"] == 1


def test_put_invalido_preserva_tarefa(client):
    tarefa = client.post("/tarefas", json={"titulo": "Preservar"}).json()
    assert client.put("/tarefas/1", json={"titulo": "Incompleta"}).status_code == 422
    assert client.get("/tarefas/1").json() == tarefa


def test_nova_instancia_comeca_vazia(client):
    client.post("/tarefas", json={"titulo": "Estado da primeira instância"})
    with TestClient(create_app()) as nova:
        assert nova.get("/tarefas").json() == []
        assert nova.post("/tarefas", json={"titulo": "Nova instância"}).json()["id"] == 1
    assert len(client.get("/tarefas").json()) == 1
