# Passo 20 — API HTTP oficial

Status: **parcialmente concluído**.

Esta etapa implementa o adaptador FastAPI, os quatro caminhos oficiais, schemas
públicos, mappers, tratamento de 404/409/503 e acesso consultivo ao SQLite. A
execução do grafo permanece atrás de `WorkflowExecutionPort`; a composição
definitiva com Runner, App e sessões ADK foi reservada ao Passo 21.

## Índice

1. [Arquitetura](01-arquitetura-da-api.md)
2. [Contrato](02-contrato-oficial.md)
3. [Schemas de entrada](03-schemas-de-entrada.md)
4. [Schemas de saída](04-schemas-de-saida.md)
5. [Abertura](05-abertura-de-pedidos.md)
6. [Respostas](06-respostas-de-pendencias.md)
7. [Consultas](07-consulta-de-pedidos.md)
8. [Trilha](08-consulta-da-trilha.md)
9. [Estados](09-mapeamento-de-estados.md)
10. [Erros](10-tratamento-de-erros.md)
11. [Integração](11-integracao-com-aplicacao.md)
12. [Ciclo de vida](12-ciclo-de-vida.md)
13. [Configuração](13-configuracao-e-execucao.md)
14. [Exemplos](14-exemplos-http.md)
15. [Validação](15-validacao-de-contratos.md)
16. [Validação integrada preliminar](16-validacao-integrada-preliminar.md)
17. [Invariantes](17-invariantes-e-rastreabilidade.md)
18. [Decisões e riscos](18-decisoes-e-riscos.md)

## Resultado

- Rotas e OpenAPI: implementados e validados.
- Schemas estritos e mappers: implementados.
- Persistência consultiva e trilha: integradas aos repositórios existentes.
- Executor real do workflow: fronteira preparada, composição pendente do Passo 21.
- Auditoria completa por hooks/plugins: escopo do Passo 22.
