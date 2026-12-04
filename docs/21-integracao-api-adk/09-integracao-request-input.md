# Integração RequestInput

O ADK emite `Event.long_running_tool_ids` e uma chamada `adk_request_input`.
O identificador é associado à pendência ativa e à sessão. A resposta HTTP é
convertida em `types.Content` com `types.FunctionResponse`, usando `texto` ou
`aprovado` conforme o contrato de domínio.
