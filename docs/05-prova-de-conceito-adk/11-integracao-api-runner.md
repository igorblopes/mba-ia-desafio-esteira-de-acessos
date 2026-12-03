# 11 — Integração API e Runner

Um endpoint FastAPI experimental criou uma sessão e executou um workflow determinístico com `Runner`, retornando o output serializado. O POC não é a API definitiva: faltam autenticação, correlação, autorização, idempotência, observabilidade e limites operacionais.

Conclusão: a composição API → sessão → runner é viável; o contrato HTTP deve ser definido na arquitetura de aplicação e não acoplado ao formato interno de eventos.

