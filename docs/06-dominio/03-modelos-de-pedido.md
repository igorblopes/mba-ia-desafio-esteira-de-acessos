# Modelos de pedido

PedidoInterpretado aceita campos ausentes e rejeita campos adicionais. Não possui acessos, aprovação, operações ou estado final; isso protege a autoridade determinística.

PedidoAdmissaoValidado exige colaborador, time, cargo e nível. PedidoDesligamentoValidado exige colaborador identificado e e-mail confirmado; não gera e-mail para substituir consulta ao diretório.

Pedido separa texto original, interpretação, validação, pendência, plano, estado e resultados. validar_para_execucao impede execução sem validação e plano.
