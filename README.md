# Exercício 4.1 — API REST de tarefas

**Aluno:** Anderson Wesney de Almeida Souza.
**Disciplina:** Transformação Digital no Governo — IDP.

API de uma lista de tarefas com FastAPI e Uvicorn, conforme o [contrato do professor](https://github.com/alexlopespereira/idp_governodigital/blob/main/exercicios/tutorial_4.1.md). Cada tarefa possui `id`, `titulo` e `concluida`. Os dados ficam em memória e são apagados quando o processo reinicia.

## Instalação e execução

Use Python 3.10 ou superior, na raiz deste repositório:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Em Linux/macOS, substitua `.venv\Scripts\python.exe` por `.venv/bin/python`.

Execute com um único processo. O armazenamento em memória é próprio de cada processo; múltiplos workers não compartilham tarefas. A API deste exercício é separada da página HTML usada nos exercícios anteriores.

## Endpoints

| Método | Rota | Comportamento |
|---|---|---|
| GET | `/health` | `200`, `{"status":"ok"}` |
| POST | `/tarefas` | Recebe `{"titulo":"..."}` e devolve `201`, com ID incremental e `concluida:false`. |
| GET | `/tarefas` | Devolve a lista completa; inicialmente `[]`. |
| GET | `/tarefas/{id}` | Devolve a tarefa ou `404`. |
| PUT | `/tarefas/{id}` | Substitui título e conclusão, devolvendo a tarefa atualizada; `404` se ausente. |

O primeiro ID de um processo recém-iniciado é 1. O PUT preserva o ID e não cria uma tarefa inexistente. Corpos inválidos são rejeitados pelo FastAPI/Pydantic.

## Estrutura

- [app/main.py](app/main.py): aplicação e armazenamento em memória.
- [requirements.txt](requirements.txt): versões das dependências de execução.
- [requirements-dev.txt](requirements-dev.txt): dependências dos testes.
- [tests/test_api.py](tests/test_api.py): verificações do contrato HTTP.
- [.autograde-exercise](.autograde-exercise): marcador `4.1`.

## Testes e avaliação

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

Para avaliar, deixe a API rodando em `localhost:8000` e use outro terminal na raiz deste repositório:

```powershell
autograde validar 4.1
```

Reinicie a API antes de cada avaliação oficial, para que o POST inicial crie a tarefa de ID 1. O autograder executa requisições HTTP reais. Os testes locais criam aplicações isoladas e não alteram o processo em execução.

## Decisões de implementação

FastAPI declara o contrato e a validação dos corpos. Uma fábrica de aplicação permite estado isolado por instância e testes independentes. As operações de memória são executadas sem espera dentro de handlers assíncronos; a execução prevista usa um worker. O erro `404` tem o mesmo significado para consulta e atualização de um ID ausente.
