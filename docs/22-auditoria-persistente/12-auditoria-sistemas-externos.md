# Sistemas externos

`ResilientOperationExecutor` pode emitir eventos por operação e tentativa,
incluindo sistema, recurso, status semântico, `operacao_id`, `tentativa_id` e
resultado. A auditoria não chama adaptadores nem repete operações.
