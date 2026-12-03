# ADR-008 — Auditoria explícita persistente

- Status: Aceita como proposta
- Decisão: application service grava eventos e resultados; hooks/plugins ADK são complementares.
- Justificativa: saída do agente pode não chegar a plugin e trilha precisa sobreviver ao restart.
- Consequências: mais pontos de chamada explícitos, maior confiabilidade.
- Requisitos: RF-018/020, RNF-008, cenário 11.
- Validação: consulta de trilha e restart.

