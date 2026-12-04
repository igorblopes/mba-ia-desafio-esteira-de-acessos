# Persistência atômica

`consumir_aprovacao_atomica` verifica pedido, tipo e estado; grava a resposta,
insere `DecisaoGestor` e marca a pendência como consumida na mesma transação.
Qualquer falha faz rollback. O índice único de respostas e o estado condicional
impedem consumo concorrente ou repetido.
