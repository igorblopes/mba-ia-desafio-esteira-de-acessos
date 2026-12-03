# 16 — Limitações e alternativas

- Gemini real, output schema real, comparação de modelos e POC integrado: bloqueados sem credencial.
- SQLite valida desenvolvimento e retomada local; produção exige banco durável com concorrência e backup adequados.
- `DatabaseSessionService` não foi adotado por depender de SQLAlchemy ausente neste lockfile.
- Retry do ADK não substitui idempotência de negócio.
- Plugins foram inspecionados, mas o formato final de auditoria ainda precisa ser implementado.

Alternativa comprovada para a maior parte do fluxo: workflows determinísticos com `FunctionNode`/`JoinNode`, usando o agente apenas como interpretador sem ferramentas de escrita.

