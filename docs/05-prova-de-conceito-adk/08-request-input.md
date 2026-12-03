# 08 — RequestInput

`RequestInput` emite uma interrupção com identificador e schema de resposta. O POC retomou o mesmo workflow enviando uma `FunctionResponse` com o nome `adk_request_input` e o mesmo identificador.

Resultado: a execução suspendeu, recebeu `approved=true` e continuou no nó seguinte. A API de produção deve persistir o identificador, schema, status e consumidor antes de expor a pendência.

