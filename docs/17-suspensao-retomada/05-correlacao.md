# Correlação

`pedido_id`, `session_id`, `interrupt_id` e `invocation_id` possuem funções
distintas. A retomada exige que pedido e interrupt estejam presentes no
checkpoint e que o estado seja `suspensa`; divergências resultam em
`ExecutionCorrelationError`.
