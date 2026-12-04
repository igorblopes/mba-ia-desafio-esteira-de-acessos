# Passo 21 — Integração API e Google ADK

Status: **parcialmente concluído**.

Foi implementado o adaptador `ADKWorkflowExecution`, com `App` usando o grafo
principal como raiz, `Runner`, `SqliteSessionService`, associação persistente
entre pedido e sessão, checkpoints de execução, captura de eventos,
`RequestInput` e retomada por `FunctionResponse`.

A composição de produção dos callbacks de admissão/desligamento e a execução
com Gemini, MCP e simuladores ainda precisam ser validadas ponta a ponta. O
Passo 22 continua responsável pela instrumentação completa da trilha.

## Índice

1. [Arquitetura](01-arquitetura-da-integracao.md)
2. [Compatibilidade](02-compatibilidade-google-adk.md)
3. [App](03-configuracao-app.md)
4. [Runner](04-configuracao-runner.md)
5. [Sessões](05-gerenciamento-de-sessoes.md)
6. [Identidades](06-correlacao-de-identidades.md)
7. [Execução personalizada](07-execucao-personalizada.md)
8. [Eventos](08-processamento-de-eventos.md)
9. [RequestInput](09-integracao-request-input.md)
10. [Estabilização](10-estabilizacao-da-espera.md)
11. [HTTP](11-abertura-e-respostas-http.md)
12. [Replay](12-consumo-unico-e-replay.md)
13. [Reinício](13-recuperacao-apos-reinicio.md)
14. [Paralelismo](14-paralelismo-e-idempotencia.md)
15. [Ciclo de vida](15-ciclo-de-vida-da-aplicacao.md)
16. [Falhas](16-tratamento-de-falhas.md)
17. [Auditoria](17-preparacao-para-auditoria.md)
18. [Validação](18-validacao-integrada.md)
19. [Tiago](19-cenario-oficial-tiago.md)
20. [Rastreabilidade](20-invariantes-e-rastreabilidade.md)
21. [Riscos](21-decisoes-e-riscos.md)
