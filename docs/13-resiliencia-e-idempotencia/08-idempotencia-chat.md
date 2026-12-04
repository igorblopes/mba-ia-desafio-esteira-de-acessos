# Chat

Todas as tentativas recebem a mesma `operacao.chave_idempotencia`. O simulador confirmou três `503`, uma tentativa `201` e um único registro. Reconciliação consulta registros sem eliminar duplicidades silenciosamente.
