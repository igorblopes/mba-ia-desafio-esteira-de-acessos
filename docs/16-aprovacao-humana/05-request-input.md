# RequestInput

`create_approval_request_node` cria um `FunctionNode` ADK chamado
`solicitar_aprovacao`. Ele persiste a pendência e devolve `RequestInput` com
schema booleano obrigatório. A referência do interrupt é associada depois que
o evento ADK for emitido por `PendenciaSqliteRepository.associar_interrupcao`.
