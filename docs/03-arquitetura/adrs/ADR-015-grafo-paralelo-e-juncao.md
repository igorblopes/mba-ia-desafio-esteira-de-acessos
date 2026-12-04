# ADR-015 — Grafo paralelo e junção do provisionamento

Status: Aceita

## Decisão

O provisionamento dos quatro sistemas será orquestrado por um `Workflow` nativo do
Google ADK 2.2.0. Um nó de preparação distribui o mesmo `ProvisioningInput` para
quatro `FunctionNode`s independentes. Um `JoinNode` aguarda todos os ramos e um
último nó determinístico consolida os resultados.

## Garantias

- nenhum ramo conclui a admissão isoladamente;
- a consolidação identifica ramos faltantes, falhas, operações desconhecidas,
  adiamentos e recusas;
- a elegibilidade para conclusão é apenas um resultado de negócio, não uma
  transição automática de estado;
- cada ramo continua usando as estratégias e a resiliência implementadas nos
  passos anteriores.

## Consequências

O fan-out/fan-in e a sobreposição temporal ficam demonstráveis no Runner oficial
do ADK. Persistência de checkpoint, retomada após interrupção e aprovação humana
continuam desacopladas para os passos seguintes.
