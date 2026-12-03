# ADR-008 — Auditoria explícita persistente

- Status: Aceita como proposta
- Decisão: application service grava eventos e resultados; hooks/plugins ADK são complementares.
- Justificativa: saída do agente pode não chegar a plugin e trilha precisa sobreviver ao restart.
- Consequências: mais pontos de chamada explícitos, maior confiabilidade.
- Requisitos: RF-018/020, RNF-008, cenário 11.
- Validação: consulta de trilha e restart.

## Validação no Passo 5

A superfície de callbacks de `BasePlugin` foi inspecionada, mas o coletor final de auditoria ainda não foi implementado. A decisão por auditoria explícita permanece; callbacks são pontos de integração, não a garantia de durabilidade.
