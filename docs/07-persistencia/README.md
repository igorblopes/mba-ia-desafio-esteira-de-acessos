# Passo 7 — Persistência e gerenciamento de estados

Implementação baseada em SQLite para o estado de negócio e no SqliteSessionService nativo do ADK para o estado de execução da sessão. A aplicação mantém uma associação pedido–sessão própria; não há promessa de transação distribuída entre os dois mecanismos.

## Documentos

1. [Estratégia](01-estrategia-de-persistencia.md)
2. [Modelo de armazenamento](02-modelo-de-armazenamento.md)
3. [Repositórios](03-repositorios.md)
4. [Sessões ADK](04-sessoes-google-adk.md)
5. [Pendências](05-pendencias-e-respostas.md)
6. [Operações](06-operacoes-e-idempotencia.md)
7. [Estados](07-gerenciamento-de-estados.md)
8. [Transações](08-transacoes-e-concorrencia.md)
9. [Recuperação](09-recuperacao-apos-reinicio.md)
10. [Auditoria](10-persistencia-da-auditoria.md)
11. [Aplicação e ADK](11-consistencia-aplicacao-adk.md)
12. [Configuração](12-configuracao-e-operacao.md)
13. [Validação](13-validacao-da-persistencia.md)
14. [Rastreabilidade](14-rastreabilidade-e-riscos.md)
15. [Diagramas](15-diagramas.md)

Status: PARCIALMENTE CONCLUÍDO. A camada persistente e seus cenários estão validados; integração com workflow definitivo, API e efeitos externos fica para etapas posteriores.
