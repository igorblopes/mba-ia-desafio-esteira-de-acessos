# 14 — Limites do agente

O agente de interpretação do POC foi criado com `tools=[]`; a inspeção confirmou zero ferramentas de escrita. O resultado é um limite estrutural verificável, não apenas uma instrução no prompt.

Agentes não devem possuir ferramentas de provisionamento, remoção ou alteração de grupos. Efeitos ficam em serviços determinísticos, com política, aprovação e idempotência fora do agente.

