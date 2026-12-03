# 13 — Falhas e retentativas

`RetryConfig(max_attempts=3, ...)` foi exercitado em `FunctionNode`: duas falhas transitórias foram seguidas por sucesso na terceira tentativa.

Limitação observada nos logs do ADK: a contagem de retry não é persistida ao retomar. Portanto, retentativas de efeitos externos precisam de idempotency key e estado próprio; não se deve repetir automaticamente uma operação de provisionamento só porque o runner foi reiniciado.

