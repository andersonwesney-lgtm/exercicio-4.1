"""API REST de tarefas com armazenamento em memória por aplicação."""

from itertools import count

from fastapi import FastAPI
from pydantic import BaseModel


class TarefaEntrada(BaseModel):
    titulo: str


class Tarefa(BaseModel):
    id: int
    titulo: str
    concluida: bool


def create_app() -> FastAPI:
    api = FastAPI(title="API de tarefas — Exercício 4.1")
    tarefas: dict[int, Tarefa] = {}
    ids = count(1)

    @api.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @api.post("/tarefas", status_code=201, response_model=Tarefa)
    async def criar_tarefa(entrada: TarefaEntrada) -> Tarefa:
        tarefa = Tarefa(id=next(ids), titulo=entrada.titulo, concluida=False)
        tarefas[tarefa.id] = tarefa
        return tarefa

    return api


app = create_app()
