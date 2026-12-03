# ADR-005 — Identidade estável por operação lógica

- Status: Aceita como proposta
- Decisão: persistir `operation_id` e chave lógica; reusar em retries/retomadas; chat usa chave derivada estável; nuvem reconcilia por estado.
- Alternativas: chave aleatória por tentativa, compensação posterior.
- Justificativa: evita duplicidade transitória, especialmente G3.
- Consequências: requer locks e estados `unknown`.
- Requisitos: RF-012/013, RNF-003/004.
- Validação: cenário 8.

