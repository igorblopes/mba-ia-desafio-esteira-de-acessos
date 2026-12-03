# 22. Plano de prova de conceito do ADK

| ID | Hipótese/experimento | Criticidade | Sucesso/evidência | Fallback |
|---|---|---:|---|---|
| POC-01 | schema extrai português, nulos e não troca cargo/nível | alta | fixtures de pedidos e JSON válido | agente com prompt/schema mais restritivo |
| POC-02 | agente captura output estruturado no Runner | alta | output disponível ao nó | wrapper de execução |
| POC-03 | ADK integra cliente MCP streamable HTTP | alta | quatro consultas e log | gateway MCP externo ao agente |
| POC-04 | nó determinístico e roteamento são suportados | alta | tipos admissão/desligamento | orquestrador application |
| POC-05 | quatro ramos executam em paralelo e fazem join | alta | timestamps sobrepostos | `asyncio.gather` |
| POC-06 | RequestInput pausa apenas ramo e irmãos continuam | alta | não sensíveis concluídos antes da pendência | pausa controlada pela API |
| POC-07 | sessão persiste e Runner retoma após restart | alta | pendência e contexto recuperados | SQLite de negócio + nova sessão |
| POC-08 | hooks/plugins observam eventos necessários | média | pedido extraído e chamadas auditáveis | auditoria explícita |
| POC-09 | integração App/Runner/API funciona | alta | POST, pausa, resposta e GET | serviço de aplicação em torno do Runner |
| POC-10 | modelos Gemini candidatos atendem latência/cota | alta | qualidade, tempo e quota medidos | modelo alternativo permitido |

Ordem: POC-01/02, 03, 04, 05/06, 07/09, 08, 10. Cada POC deve registrar versão ADK, modelo, prompt, latência, erros e impacto. Não executar nesta etapa.

