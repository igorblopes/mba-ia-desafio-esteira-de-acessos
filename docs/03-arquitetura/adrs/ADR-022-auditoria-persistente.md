# ADR-022 — Auditoria híbrida persistente

## Decisão

A trilha usa `AuditService` e `AuditoriaSqliteRepository` como núcleo. O
`AuditPlugin` observa o ciclo do Runner ADK, enquanto registros explícitos
capturam fatos de negócio que plugins não recebem de forma confiável, como
pedido estruturado, validação, decisões e tentativas externas.

Eventos recebem identidade própria, sequência transacional por pedido, UTC e
detalhes sanitizados. A auditoria é explicativa e não autoriza operações.

## Consequências

O histórico sobrevive a reinícios e pode ser consultado pela API existente.
Falhas de auditoria são tratadas de forma fail-open nos pontos de observação
para não repetir efeitos externos; o risco é documentado para monitoramento.
Cobertura completa da saída de todos os serviços ainda depende da composição
dos serviços reais e da validação integrada.
