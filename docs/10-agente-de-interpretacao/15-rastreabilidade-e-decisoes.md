# Rastreabilidade e decisões

| Requisito | Componente | Evidência | Status |
|---|---|---|---|
| interpretação estruturada | LlmAgent + PedidoInterpretado | schema/import | implementado |
| ausência explícita | campos opcionais | validação controlada | implementado |
| limites de autoridade | tools=[] e extra=forbid | inspeção/controlado | validado |
| complementar | InterpretationContext | contrato | implementado |
| ADK Runner | InterpretationService | código compatível | implementado |
| Gemini real | execução oficial | sem chave disponível | bloqueado |

ADR-002 permanece válido: o agente interpreta sem escrever. O Passo 11 deverá confirmar informações pelo MCP e construir pedidos validados.
