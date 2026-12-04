# Abertura e respostas HTTP

`create_app` aceita `workflow_executor`; assim a API pode ser composta com
`ADKWorkflowExecution` sem conhecer Runner ou schemas do ADK. O serviço HTTP
continua responsável por persistir o pedido, consumir a pendência e mapear o
resultado público.
