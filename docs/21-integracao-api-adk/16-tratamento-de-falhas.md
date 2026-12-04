# Tratamento de falhas

Falhas do Runner são encapsuladas em `ADKExecutionError` e mapeadas pela API
para 503. Divergência entre pedido, sessão, interrupt ou checkpoint impede a
retomada. Nenhuma consulta inicia execução.
