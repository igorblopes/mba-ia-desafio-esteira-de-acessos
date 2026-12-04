# MCP e validação

`PedidoValidator` registra `validacao_concluida` com o resultado e problemas
sanitizados quando recebe `pedido_id`. A camada MCP permanece responsável pela
consulta; o evento de cada chamada MCP detalhada depende da composição do
gateway com um contexto de auditoria.
