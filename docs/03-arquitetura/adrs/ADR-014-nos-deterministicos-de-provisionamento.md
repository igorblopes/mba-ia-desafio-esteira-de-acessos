# ADR-014 — Nós determinísticos de provisionamento

Status: Aceita

## Decisão

O workflow terá quatro `FunctionNode`s explícitos do Google ADK 2.2.0, apoiados por um serviço de provisionamento compartilhado. A entrada confiável contém apenas admissão validada e plano determinístico; recursos sensíveis exigem `DecisaoGestor` aprovada e vinculada ao pedido.

## Consequências

Os ramos permanecem independentes e reutilizam o executor resiliente. Fan-out/fan-in, aprovação humana definitiva e conclusão global continuam fora desta etapa.
