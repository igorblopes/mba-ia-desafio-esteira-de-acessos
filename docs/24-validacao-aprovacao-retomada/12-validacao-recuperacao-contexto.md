# Recuperação de contexto

`DurableExecutionService.recover` recupera a referência por pedido e confere sessão e interrupt. `ADKWorkflowExecution.responder` reconstrói o acesso à sessão SQLite, valida a correlação, marca a retomada e envia `FunctionResponse` ao mesmo interrupt.

A recuperação foi demonstrada cross-process no experimento controlado; não foi demonstrada com a aplicação HTTP completa.
