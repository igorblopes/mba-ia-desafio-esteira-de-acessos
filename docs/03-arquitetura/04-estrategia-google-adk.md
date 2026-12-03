# 4. Estratégia Google ADK

| Recurso | Uso proposto | Status |
|---|---|---|
| Agent | único interpretador | compatibilidade da série 2 a validar |
| Output schema | `StructuredRequest` | hipótese a validar com nulos |
| App | agrupar agente e configuração | hipótese ADK |
| Runner | executar interpretação/sessão | hipótese ADK |
| Sessions | contexto conversacional mínimo | persistência de negócio é SQLite |
| Workflows/nós | usar quando suportar determinismo | validar API exata |
| Roteamento | tipo/pendência em código | desenho independente do framework |
| Ramos/junção | quatro adapters concorrentes | validar; fallback `asyncio.gather` no serviço |
| RequestInput | integração conceitual de pausa | validar comportamento em ramo paralelo |
| Hooks/plugins | observação de agente, não única auditoria | validar captura de output |
| MCP | cliente oficial/compatível para diretório | endpoint confirmado no Passo 2 |

O ADK não será considerado fonte de verdade do pedido: transações, pendências, operações e auditoria ficam no repositório da aplicação. Se a API exata da série 2 não suportar um nó, join ou retomada como esperado, a alternativa é um orquestrador determinístico dentro do monólito que invoque o Runner apenas para interpretação, preservando o requisito de uso do ADK sem depender de comportamento não comprovado.

## Fatos versus hipóteses

Confirmados: ADK série 2 é obrigatório pelo enunciado, MCP e simuladores existem. Não confirmados neste passo: nomes de classes, callbacks de pausa, serialização de sessão, captura de saída de agente e semântica de paralelismo. A lista de validação está em [22](22-plano-de-prova-de-conceito.md).

