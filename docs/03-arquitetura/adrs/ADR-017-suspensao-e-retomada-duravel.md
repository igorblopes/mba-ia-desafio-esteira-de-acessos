# ADR-017 — Suspensão e retomada durável do workflow

Status: Aceita para o Passo 17

## Decisão

As sessões e eventos do ADK usam `SqliteSessionService` no mesmo SQLite
configurável da aplicação. Além dessa fonte de execução, a aplicação mantém um
checkpoint mínimo em `workflow_execucoes`, correlacionando pedido, `app_name`,
`user_id`, `session_id`, workflow, estado, interrupt e invocation.

O checkpoint não substitui o ADK: ele permite localizar a sessão correta,
validar a correlação da resposta e reconstruir os componentes em outro processo.
O estado de negócio continua nos repositórios de pedidos, planos, pendências,
decisões e operações.

## Consequências

- o processo pode terminar durante uma espera estabilizada;
- uma nova instância recupera a sessão persistente e o interrupt original;
- a correlação incorreta é rejeitada antes da retomada;
- a prova desta etapa é uma composição mínima de `Runner`, sem endpoints HTTP;
- a retomada do grafo completo de provisionamento permanece para a integração
  definitiva dos passos seguintes.
