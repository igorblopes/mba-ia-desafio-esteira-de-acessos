# Arquitetura da validação

`PedidoValidator` recebe fatos interpretados, consulta somente `DiretorioGateway` e retorna um `ResultadoValidacaoPedido`. Ele não chama Gemini, política, sistemas externos de acesso ou operações de escrita.

O fluxo é: interpretação → validação estrutural → consultas MCP → canonicalização → resultado ou pendência. A orquestração ADK futura consumirá esse resultado.
