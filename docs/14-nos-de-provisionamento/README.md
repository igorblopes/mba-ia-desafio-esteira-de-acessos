# Passo 14 — Nós determinísticos de provisionamento

Esta etapa transforma somente recursos de um `PlanoAcessos` válido em operações externas. A barreira exige admissão validada, identidade compatível, plano pertencente ao pedido e autorização específica para recursos sensíveis.

Os quatro nós são `FunctionNode` do ADK 2.2.0 e usam as estratégias resilientes do Passo 13. Fan-out/fan-in definitivo, aprovação e workflow completo permanecem nos passos seguintes.

Status: **parcialmente concluído**. Os nós e contratos foram implementados; a composição definitiva do grafo ainda não foi iniciada.
