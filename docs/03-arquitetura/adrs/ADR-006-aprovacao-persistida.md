# ADR-006 — Pendência humana persistida e consumível

- Status: Aceita como proposta; RequestInput pendente de POC
- Decisão: pendência é entidade de negócio com consumo transacional; RequestInput é integração opcional.
- Justificativa: reinício e 409 não podem depender da memória ADK.
- Consequências: retomar exige reidratar contexto.
- Requisitos: RF-009–011/019, G2.
- Validação: POC-06/07.

