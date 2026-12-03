# Operações e idempotência

Operação, tentativa e resultado têm payloads e identidades separadas. A chave de idempotência possui restrição UNIQUE e é gravada na operação lógica, não em cada tentativa.

Resultado ambíguo mantém requer_reconciliacao e não é convertido em falha sem efeito. A persistência não prova que o sistema externo aplicou ou não o acesso; isso requer reconciliação futura.
