# Correlação de identidades

| Identidade | Fonte | Persistência |
|---|---|---|
| Pedido | `novo_id("pedido")` | `pedidos` |
| Sessão | `sessao-{pedido_id}` | ADK + `pedido_sessoes` |
| Execução | referência durável | `workflow_execucoes` |
| Interrupt | ADK `long_running_tool_ids` | checkpoint + pendência |
| Pendência | `novo_id("pend")` | `pendencias` |
