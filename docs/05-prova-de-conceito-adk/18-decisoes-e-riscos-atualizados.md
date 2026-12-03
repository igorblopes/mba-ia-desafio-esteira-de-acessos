# 18 — Decisões e riscos atualizados

1. Manter ADK 2.2.0 fixado no lockfile até executar uma matriz de regressão em upgrade.
2. Manter `SqliteSessionService` como prova local; separar sessão ADK de estado transacional da aplicação.
3. Usar fan-out/fan-in por workflow e `JoinNode`; não depender de classes inexistentes no contrato instalado.
4. Manter `RequestInput` como mecanismo de suspensão, com pendência própria e consumo condicional.
5. Proibir ferramentas de escrita no agente interpretador.
6. Não escolher modelo, custo ou cota sem execução com credencial autorizada.

Risco principal remanescente: o comportamento do modelo Gemini e do output schema em casos ambíguos ainda não tem evidência local.

