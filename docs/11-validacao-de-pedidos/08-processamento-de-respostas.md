# Processamento de respostas

`processar_resposta` verifica pedido e pendência ativa, chama `consumir_atomica` e só então solicita interpretação complementar. `combinar_pedido` atualiza apenas o campo da pendência, preserva os demais e rejeita alteração silenciosa de tipo ou pessoa.
