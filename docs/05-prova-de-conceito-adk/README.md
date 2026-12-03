# Passo 5 — Prova de conceito do Google ADK

Esta pasta registra a pesquisa e os POCs isolados em `experimentos/adk/` para os recursos críticos da esteira de acessos.

## Resultado executivo

O núcleo determinístico foi validado com ADK 2.2.0: `FunctionNode`, roteamento condicional, fan-out/fan-in, `JoinNode`, `RequestInput`, retomada programática, persistência SQLite, `Runner`, retries e limite estrutural de ferramentas. A integração MCP local também foi exercitada contra o diretório Nimbus.

Os POCs que dependem de Gemini (`01`, `02`, `18` e `19`) ficaram `BLOQUEADO_NO_API_KEY`, pois o ambiente não possui `GOOGLE_API_KEY`. Portanto, o passo é **PARCIALMENTE CONCLUÍDO**: a mecânica da orquestração está validada, mas qualidade do modelo, cotas e saída estruturada real ainda precisam de uma execução autorizada em ambiente com credencial.

## Inventário

| POC | Tema | Status |
|---|---|---|
| 01–02 | agente Gemini e output schema | BLOQUEADO |
| 03–05 | respostas complementares e nós determinísticos | VALIDADO |
| 06–08 | roteamento, paralelismo e junção | VALIDADO |
| 09–10 | RequestInput e suspensão parcial | VALIDADO |
| 11–13 | persistência, retomada e consumo único | VALIDADO |
| 14–16 | API/Runner, plugins e retry | VALIDADO/PARCIAL |
| 17 | limite de autoridade | VALIDADO |
| 18–19 | comparação e integrado | BLOQUEADO |

## Como executar

```powershell
uv run python experimentos/adk/poc_05_nos_deterministicos.py
uv run python experimentos/adk/poc_06_roteamento.py
uv run python experimentos/adk/poc_07_paralelismo.py
uv run python experimentos/adk/poc_09_request_input.py
```

POCs que usam Gemini detectam a ausência de chave e encerram sem fazer chamada externa. Não inserir chaves neste repositório.

## Fontes oficiais

- [Google ADK documentation](https://google.github.io/adk-docs/)
- [ADK Python](https://github.com/google/adk-python)
- [Workflow base nodes](https://github.com/google/adk-python/blob/main/docs/guides/workflow/base_node/index.md)
- [Agent context and state](https://github.com/google/adk-python/blob/main/docs/guides/agents/context/index.md)
- [Session management](https://github.com/google/adk-docs/blob/main/docs/sessions/session/index.md)
- [ADK releases](https://github.com/google/adk-python/releases)
- [Model Context Protocol](https://modelcontextprotocol.io/)

