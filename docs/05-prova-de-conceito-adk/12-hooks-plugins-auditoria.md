# 12 — Hooks, plugins e auditoria

O código instalado expõe `BasePlugin`/`LoggingPlugin` e callbacks de execução, agente, modelo, ferramenta e evento. A API foi inspecionada; o POC listou os callbacks disponíveis.

Status **PARCIAL**: a superfície de extensão foi confirmada, mas não foi implementado um coletor completo de auditoria. Auditoria de produção deve ser append-only, redigida de segredos e complementar aos logs técnicos, nunca depender apenas de callbacks em memória.

