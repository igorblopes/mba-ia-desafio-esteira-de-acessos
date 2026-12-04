# Contratos

`ApprovalRequest` preserva pedido, pendência, colaborador, time, gestor, plano,
recursos sensíveis, sessão e referência ADK. `ApprovalResponse` usa `StrictBool`
e `extra="forbid"`; assim `false` é válido, mas texto, `null`, `1` e campos
adicionais são rejeitados.
