# Schemas de agentes, workflows e API

agents.schemas.PedidoInterpretado é o schema seguro do agente e rejeita campos extras. workflows.contracts.EstadoWorkflow contém apenas dados serializáveis: IDs, modelos, dicionários e listas; não contém clientes, conexões, funções ou objetos ADK.

api.schemas preserva os cinco campos obrigatórios: pedido_id, situacao, pendencia, pedido e acessos. Abertura, respostas de informação ou aprovação e auditoria também estão modeladas. Rotas e códigos HTTP ficam para o Passo 20.
