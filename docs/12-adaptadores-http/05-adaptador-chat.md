# Adaptador de chat

Implementa associação, consulta de registros e remoção. A chave recebida é enviada inalterada em `Idempotency-Key`; a consulta preserva registros duplicados. `200` com a mesma chave é `JA_EXISTENTE`.
