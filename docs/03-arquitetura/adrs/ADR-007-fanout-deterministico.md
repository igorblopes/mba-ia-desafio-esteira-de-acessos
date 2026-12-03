# ADR-007 — Fan-out determinístico com join

- Status: Pendente de validação ADK
- Decisão: quatro adaptadores iniciam em paralelo após plano validado; `asyncio.gather` é fallback.
- Alternativas: sequência, quatro serviços, dependência exclusiva de grafo ADK.
- Justificativa: atende G4 sem infraestrutura adicional.
- Consequências: retry/lock por ramo e join obrigatório.
- Requisitos: RF-012, RN-015, G4.
- Validação: POC-05 e cenário 2.

