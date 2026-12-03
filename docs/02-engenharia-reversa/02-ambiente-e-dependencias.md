# 2. Ambiente e dependências

## Configuração

`pyproject.toml` exige Python `>=3.12`, pacote `nimbus` versão `0.1.0`, build `uv_build` e dependências diretas `fastapi`, `uvicorn`, `mcp>=1.20,<2`, `pydantic` e `httpx`. O grupo de desenvolvimento contém `pytest`. O ambiente observado usou Python 3.12.15 (selecionado pelo uv), uv 0.12.23 e MCP 1.30.0.

Não há ADK, Gemini, `.env` ou dependências da solução no repositório-base. `uv.lock` registra a resolução do ambiente; `uv sync` criou `.venv` e instalou 39 pacotes.

## Entry points

| Comando | Entry point | Efeito |
|---|---|---|
| `uv sync` | uv | resolve/instala o pacote e dependências |
| `uv run nimbus-sistemas` | `nimbus.sistemas:main` | FastAPI em `127.0.0.1:8100` |
| `uv run nimbus-diretorio` | `nimbus.diretorio_mcp:main` | MCP streamable HTTP em `127.0.0.1:8765/mcp` |
| `uv run nimbus-verificar` | `nimbus.verificar:main` | CLI que consulta `/admin/estado` |

O parâmetro opcional `NIMBUS_SISTEMAS_URL` altera o alvo do verificador. `NIMBUS_ESPERA_MS` altera a espera padrão de escrita (800 ms); os testes reduzem-na para 5 ms.

## Armazenamento e arquivos gerados

O estado dos sistemas é exclusivamente em memória do processo. `reset()` recria o estado inicial a partir de `dados/`; não há banco. O servidor MCP grava `var/diretorio-consultas.log` em append. Os simuladores registram chamadas somente em memória e expõem-nas por `/admin/registro`.

## Pré-requisitos e execução validada

Na raiz do projeto:

```bash
uv sync
uv run nimbus-sistemas
uv run nimbus-diretorio
uv run pytest -q
```

Resultado observado: `10 passed, 2 warnings`. Os warnings são de compatibilidade/depreciação em `httpx`/Starlette, não falhas do ambiente.

