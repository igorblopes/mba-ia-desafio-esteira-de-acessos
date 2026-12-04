# Decisões e riscos

| Decisão | Evidência | Status |
|---|---|---|
| cliente determinístico, não ferramenta do agente | POC-04 e arquitetura | mantida |
| streamable HTTP do SDK instalado | assinatura e execução real | validada |
| gestor via consultar_time | servidor não possui consultar_gestor | validada |
| níveis via listar_cargos | resposta real contém niveis | validada |
| conexão por contexto | AsyncExitStack e DELETE observado | validada |

Riscos residuais: o servidor é dependência externa, não há retry automático nesta etapa e a validação completa do pedido ainda não foi implementada.
