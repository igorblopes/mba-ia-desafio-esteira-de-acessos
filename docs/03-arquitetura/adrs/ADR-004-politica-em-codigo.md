# ADR-004 — Política determinística fora do agente

- Status: Aceita como proposta
- Decisão: motor puro lê política e produz plano imutável; LLM não acessa decisão.
- Alternativas: pedir lista ao modelo, regra em prompt.
- Justificativa: garante G1 e auditabilidade.
- Consequências: mudança de política exige código/configuração controlada.
- Requisitos: RF-006, RN-005–006, G1.
- Validação: verificador e inspeção no Passo 8.

