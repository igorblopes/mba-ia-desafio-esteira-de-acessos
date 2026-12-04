# Checkpoint de execução

`ReferenciaExecucaoWorkflow` preserva `pedido_id`, `app_name`, `user_id`,
`session_id`, nome do workflow, estado, `interrupt_id`, `invocation_id`, nó e
timestamp. O índice único de interrupt evita que o mesmo identificador seja
associado a dois pedidos.
