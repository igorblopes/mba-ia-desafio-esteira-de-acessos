# ADR-002 — Um agente somente para interpretação

- Status: Aceita como proposta
- Contexto: modelo deve interpretar, não decidir acessos.
- Decisão: um agente com output schema; nenhum tool de provisionamento/revogação.
- Alternativas: múltiplos agentes, agente com ferramentas de acesso.
- Justificativa: reduz inconsistência e preserva G1/G2.
- Consequências: validação determinística mais explícita; agente não automatiza efeitos.
- Requisitos: RF-002, RF-006, G1.
- Validação: POC-01/02.

