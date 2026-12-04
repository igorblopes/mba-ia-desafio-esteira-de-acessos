# Configuração da App

`ADKWorkflowExecution` constrói `App(name="grafo_principal_nimbus",
root_agent=workflow)`. O `workflow` recebido deve ser o grafo criado por
`create_main_workflow`; não há um agente paralelo como raiz.
