# ADR-018 — Workflow determinístico de desligamento

Status: Aceita para o Passo 18

## Decisão

O desligamento valida o colaborador pelo MCP, constrói o catálogo de times
GitHub e canais de chat a partir da política oficial, descobre os acessos reais
nos quatro sistemas e executa apenas operações `REVOGAR` vinculadas à
identidade canônica.

Os quatro ramos usam as estratégias resilientes existentes, preservam a mesma
identidade lógica de operação e verificam novamente a ausência após a remoção.
Resultados desconhecidos, falhas de descoberta ou acessos residuais impedem a
conclusão.

## Consequências

- recursos sensíveis são removidos sem aprovação humana;
- uma falha parcial não recria acessos já removidos;
- nuvem usa o identificador físico retornado pela consulta;
- o universo de GitHub e chat é limitado aos recursos declarados na política;
- a integração ao grafo principal permanece para o Passo 19.
