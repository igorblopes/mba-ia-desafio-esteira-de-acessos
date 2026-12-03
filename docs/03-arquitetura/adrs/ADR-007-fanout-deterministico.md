# ADR-007 — Fan-out determinístico com join

- Status: Pendente de validação ADK
- Decisão: quatro adaptadores iniciam em paralelo após plano validado; `asyncio.gather` é fallback.
- Alternativas: sequência, quatro serviços, dependência exclusiva de grafo ADK.
- Justificativa: atende G4 sem infraestrutura adicional.
- Consequências: retry/lock por ramo e join obrigatório.
- Requisitos: RF-012, RN-015, G4.
- Validação: POC-05 e cenário 2.

## Validação no Passo 5

Fan-out por edges e fan-in por `JoinNode` foram validados no ADK 2.2.0. O pacote instalado não exporta `ParallelNode`/`SequentialNode`; a arquitetura deve usar o contrato efetivamente fixado no lockfile.
