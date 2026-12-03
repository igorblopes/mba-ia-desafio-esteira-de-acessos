# ADR-003 — SQLite para estado de negócio

- Status: Pendente de validação operacional
- Contexto: restart durante pendência e auditoria persistente sem infraestrutura adicional.
- Decisão: SQLite em arquivo configurável como fonte de verdade da API.
- Alternativas: memória, JSON, banco externo, sessão ADK isolada.
- Justificativa: transações e durabilidade com baixo custo.
- Consequências: limites para concorrência ampla; adequada ao escopo.
- Requisitos: RF-019, RNF-006/008/015.
- Validação: POC-07 e teste de restart.

