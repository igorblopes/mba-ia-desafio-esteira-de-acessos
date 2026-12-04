# Execução personalizada

`ADKWorkflowExecution.abrir` cria/recupera sessão, registra checkpoint,
serializa `MainWorkflowInput` como mensagem inicial e executa o Runner.
`responder` recupera o checkpoint, valida a sessão e entrega a resposta ao
interrupt correto. O adaptador não reimplementa o grafo.
