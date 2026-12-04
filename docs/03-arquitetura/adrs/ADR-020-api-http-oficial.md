# ADR-020 — API HTTP como adaptador de execução

## Decisão

As quatro rotas oficiais serão expostas por FastAPI e delegarão os comandos ao
`HttpWorkflowService`. O serviço persiste e consulta pedidos por SQLite, mapeia
modelos internos para schemas públicos e usa `WorkflowExecutionPort` como
fronteira para o grafo principal.

## Motivo

Isso mantém regras de política, integração MCP, efeitos externos, retentativas,
reconciliação e orquestração fora da camada HTTP. O contrato de execução pode
ser conectado ao Runner/App no Passo 21 sem reescrever as rotas.

## Consequência

A API padrão inicia e expõe OpenAPI, consultas e validação estrutural. Comandos
retornam 503 enquanto a implementação concreta do executor não for composta;
nenhum resultado fictício é produzido. A trilha completa por hooks/plugins fica
para o Passo 22.
