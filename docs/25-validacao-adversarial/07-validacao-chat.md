# Chat

O adaptador envia `Idempotency-Key` com `operation.chave_idempotencia`. O experimento real configurou três falhas `indisponivel`: foram observadas quatro chamadas, resultado `criado`, quatro tentativas lógicas no executor e um único registro no canal. A chave é derivada da operação, não da tentativa.
