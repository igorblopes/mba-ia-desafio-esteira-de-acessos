# Modelo de eventos

`EventoAuditoria` possui `evento_id`, pedido, horário UTC, sequência, etapa,
tipo, detalhe, fonte e referências opcionais de sessão, execução, invocação,
pendência, operação, tentativa, sistema e resultado. `AuditEventDraft` permite
emitir o fato sem que o chamador controle a sequência.
