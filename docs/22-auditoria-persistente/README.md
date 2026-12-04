# Passo 22 — Auditoria persistente

Status: **parcialmente concluído**.

Foi implementado o modelo de evento enriquecido, `AuditService`, sanitização,
sequenciamento transacional no SQLite, plugin real do ADK e instrumentação
explícita do executor, HTTP, interpretação, validação e resiliência.

## Índice

1. [Arquitetura](01-arquitetura-da-auditoria.md)
2. [Modelo](02-modelo-de-eventos.md)
3. [Catálogo](03-catalogo-de-eventos.md)
4. [Hooks e plugins](04-hooks-e-plugins-adk.md)
5. [Correlação](05-correlacao-de-identidades.md)
6. [Persistência](06-persistencia-e-ordenacao.md)
7. [Agente](07-captura-do-agente.md)
8. [MCP e validação](08-auditoria-mcp-e-validacao.md)
9. [Políticas](09-auditoria-politicas.md)
10. [Intervenção humana](10-auditoria-intervencao-humana.md)
11. [Suspensão e retomada](11-auditoria-suspensao-retomada.md)
12. [Sistemas externos](12-auditoria-sistemas-externos.md)
13. [Retentativas](13-auditoria-retentativas-reconciliacao.md)
14. [Paralelismo](14-auditoria-paralelismo.md)
15. [Desligamento](15-auditoria-desligamento.md)
16. [Segurança](16-seguranca-e-sanitizacao.md)
17. [Falhas](17-tratamento-de-falhas.md)
18. [API](18-contrato-api-trilha.md)
19. [Tiago](19-cenario-oficial-tiago.md)
20. [Validação](20-validacao-integrada.md)
21. [Rastreabilidade](21-invariantes-e-rastreabilidade.md)
22. [Riscos](22-decisoes-e-riscos.md)
