# Operações e resultados

OperacaoAcesso mantém identidade, chave de idempotência, recurso e estado independentemente de TentativaOperacao. A chave não muda entre tentativas.

ResultadoOperacao diferencia criado, já existente, removido, já ausente, falha transitória, ambiguidade e falha permanente. Resultado ambíguo exige requer_reconciliacao=true; timeout local também pode ser representado.

Não há execução, retry, backoff ou reconciliação implementados.
