# 16. Fronteiras arquiteturais

| Fronteira | Responsabilidade | Natureza | Interface permitida |
|---|---|---|---|
| API da solução | contrato 8000, pedidos, respostas, consultas | integração/infraestrutura | HTTP público |
| Agente | interpretação do texto e extração estruturada | probabilística | ADK/Gemini/MCP conforme arquitetura futura |
| Workflow | estados, pausa, retomada, fan-out/join | determinística/orquestração | estado persistido e adaptadores |
| Motor de política | soma das camadas e classificação sensível | determinística | leitura controlada da política |
| Diretório | validar entidades e gestor | externo somente leitura | MCP `8765/mcp` |
| Quatro sistemas | aplicar/revogar acessos | externo | HTTP `8100` |
| Persistência | pedidos, pendências, respostas, auditoria | infraestrutura | escolha futura |
| Auditoria | trilha por pedido e chamadas | observabilidade | armazenamento consultável |
| Admin | reset/falhas/registro/estado | ferramenta de avaliação | não usar como dependência operacional |
| Verificador | comparação oficial | ferramenta de avaliação | CLI; não importar |

O modelo pode interpretar; não deve calcular ou alterar a autorização. A política e a coordenação de efeitos precisam ser código determinístico. `nimbus/` é fronteira externa: a aplicação futura não deve importar seus componentes, acessar `dados/diretorio.json` ou reutilizar `nimbus.verificar`.

Esta é uma decomposição de responsabilidades observada, não a arquitetura definitiva do Passo 3.

