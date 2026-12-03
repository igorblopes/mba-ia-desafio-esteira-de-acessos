# 24. Plano incremental de implementação

| Ordem | Entrega | Pré-condição/validação |
|---:|---|---|
| 1 | fixar ADK/Gemini, configuração e `.env.example` | POC/RT-001–005 |
| 2 | schemas, domínio e política pura | RF-002/006, G1 |
| 3 | persistência e máquina de estados | RF-019, G2 |
| 4 | gateway MCP e validações | RF-003–005 |
| 5 | adapters HTTP e normalização de resultados | contratos Passo 2 |
| 6 | resiliência, operações e reconciliação | G3/G5 |
| 7 | agente ADK e Runner | POC-01/02/09 |
| 8 | admission workflow, fan-out/join | G1/G2/G4 |
| 9 | offboarding workflow | G5 |
| 10 | API oficial e respostas | RF-001/010/017/018 |
| 11 | auditoria e observabilidade | RF-018/020 |
| 12 | execução dos 12 cenários e revisão | critérios oficiais |

O planejamento mantém a ordem conceitual das etapas anteriores e adiciona uma pré-validação ADK antes do código dependente. Não inclui autenticação, UI, deploy ou suíte nova como entregáveis obrigatórios.

