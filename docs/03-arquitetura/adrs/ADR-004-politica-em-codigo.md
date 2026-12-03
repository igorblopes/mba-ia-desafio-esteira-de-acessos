# ADR-004 — Política determinística fora do agente

- Status: Aceita
- Decisão: motor puro lê política e produz plano imutável; LLM não acessa decisão.
- Alternativas: pedir lista ao modelo, regra em prompt.
- Justificativa: garante G1 e auditabilidade.
- Consequências: mudança de política exige código/configuração controlada.
- Requisitos: RF-006, RN-005–006, G1.
- Validação: verificador e inspeção no Passo 8.

## Implementação no Passo 8

PolicyLoader lê a política oficial e PolicyEngine compõe, deduplica e classifica recursos sem agente ou infraestrutura externa. O plano preserva o hash SHA-256 do conteúdo carregado para rastreabilidade. O bloco sensiveis somente classifica recursos já aplicáveis.

