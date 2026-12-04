# Evidências sanitizadas

- ADK 2.2.0 executou `AuditPlugin` real.
- Eventos `invocacao_iniciada`, `evento_adk_observado` e `invocacao_concluida`
  foram persistidos no SQLite.
- Eventos explícitos do executor também foram persistidos.
- Sequências observadas foram `0, 1, 2, 3`.
- Nenhuma credencial foi registrada.
- Cenário completo de Tiago pela API ainda não foi executado.
