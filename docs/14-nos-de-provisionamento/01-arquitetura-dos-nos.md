# Arquitetura dos nós

`DeterministicProvisioningService` contém a lógica de elegibilidade e execução. `create_provisioning_nodes` adapta o serviço a quatro `FunctionNode`s nomeados, sem agente LLM nem ferramenta de escrita.
