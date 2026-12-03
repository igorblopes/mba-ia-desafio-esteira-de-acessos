# ADR-001 — Monólito modular hexagonal orientado a workflow

- Status: Aceita como proposta
- Contexto: escopo pequeno, API única, simuladores locais e alta necessidade de coordenação.
- Alternativas: microsserviços, camadas sem portas, monólito modular.
- Decisão: monólito modular com portas/adaptadores e workflow durável.
- Justificativa: menor custo operacional, fronteiras testáveis e compatibilidade com avaliação.
- Consequências: menos isolamento de processo; exige disciplina interna.
- Requisitos: RNF-010–012, RT-007, G1–G5.
- Validação: revisão da estrutura no Passo 4.

