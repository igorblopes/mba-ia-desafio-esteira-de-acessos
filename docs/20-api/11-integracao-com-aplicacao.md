# Integração com a aplicação

`HttpWorkflowService` é a fronteira de aplicação. Ele recebe comandos HTTP,
coordena persistência e chama somente o contrato `WorkflowExecutionPort` para
abrir ou retomar workflows. O motor de políticas, o executor resiliente e os
adaptadores externos permanecem fora da camada HTTP.
