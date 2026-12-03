# Passo 2 — Engenharia reversa do repositório base

## Referência analisada

- Branch: `main`
- Commit: `a2057753ee553825ef3006f0f4ef18e0fc1f3267`
- Repositório local: `D:\Projetos\Fullcycle\mba-ia-desafio-esteira-de-acessos`
- Origem configurada: fork do usuário (`igorblopes/...`); a análise foi feita sobre o checkout local existente, sem inicializar fork novo.

## Documentos

1. [Estrutura do repositório](01-estrutura-do-repositorio.md)
2. [Ambiente e dependências](02-ambiente-e-dependencias.md)
3. [Política de acessos](03-politica-de-acessos.md)
4. [Diretório da empresa](04-diretorio-da-empresa.md)
5. [Servidor MCP](05-servidor-mcp.md)
6. [Sistema de e-mail](06-sistema-email.md)
7. [Sistema GitHub](07-sistema-github.md)
8. [Sistema de chat](08-sistema-chat.md)
9. [Sistema de nuvem](09-sistema-nuvem.md)
10. [Mecanismos de falha](10-mecanismos-de-falha.md)
11. [Endpoints administrativos](11-endpoints-administrativos.md)
12. [Verificador oficial](12-verificador-oficial.md)
13. [Análise dos testes](13-analise-dos-testes.md)
14. [Experimentos e evidências](14-experimentos-e-evidencias.md)
15. [Matriz de idempotência](15-matriz-de-idempotencia.md)
16. [Fronteiras arquiteturais](16-fronteiras-arquiteturais.md)
17. [Riscos e descobertas](17-riscos-e-descobertas.md)

## Resumo executivo

O repositório fornece somente o mundo externo: política, diretório, simuladores HTTP, servidor MCP, verificador e testes. Não há agente, workflow, API da solução ou ADK. O estado dos simuladores é em memória e é reposto por reset; a evidência administrativa registra início/fim, status e efeito. O maior risco confirmado é a nuvem: POST repetido cria uma nova atribuição e não possui chave de idempotência. O chat possui idempotência somente quando a mesma chave é reutilizada.

Os testes fornecidos passaram (`10 passed`). Os serviços foram inicializados em `127.0.0.1:8100` e `127.0.0.1:8765/mcp`; consultas MCP válidas e inválidas foram realizadas e apareceram no log. O estado dos simuladores foi restaurado ao estado inicial ao final.

