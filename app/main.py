"""API REST de tarefas com armazenamento em memória por aplicação."""

from itertools import count

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


class TarefaEntrada(BaseModel):
    titulo: str


class Tarefa(BaseModel):
    id: int
    titulo: str
    concluida: bool


class TarefaAtualizacao(BaseModel):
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

    @api.get("/tarefas", response_model=list[Tarefa])
    async def listar_tarefas() -> list[Tarefa]:
        return list(tarefas.values())

    @api.get("/tarefas/{tarefa_id}", response_model=Tarefa)
    async def obter_tarefa(tarefa_id: int) -> Tarefa:
        if tarefa_id not in tarefas:
            raise HTTPException(status_code=404, detail="Tarefa não encontrada")
        return tarefas[tarefa_id]

    @api.put("/tarefas/{tarefa_id}", response_model=Tarefa)
    async def atualizar_tarefa(tarefa_id: int, entrada: TarefaAtualizacao) -> Tarefa:
        if tarefa_id not in tarefas:
            raise HTTPException(status_code=404, detail="Tarefa não encontrada")
        tarefa = Tarefa(id=tarefa_id, **entrada.model_dump())
        tarefas[tarefa_id] = tarefa
        return tarefa

    return api


app = create_app()
