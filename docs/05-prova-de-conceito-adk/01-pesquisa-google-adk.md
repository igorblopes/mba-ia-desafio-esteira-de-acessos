# 01 — Pesquisa Google ADK

O ADK fornece agentes, `Runner`, sessões, eventos, workflows e extensibilidade por plugins. A pesquisa foi feita na documentação oficial e contrastada com o código instalado em `.venv/Lib/site-packages/google/adk/`.

Para esta solução, o ADK é adequado como camada de orquestração: nós determinísticos controlam política e efeitos; um agente LLM fica restrito à interpretação de linguagem natural; MCP/HTTP entram por portas explícitas.

Fontes: [documentação ADK](https://google.github.io/adk-docs/), [repositório Python](https://github.com/google/adk-python).

