# Consumo único

`PendenciaSqliteRepository.consumir_aprovacao_atomica` consulta a pendência ativa por `pedido_id` e `pendencia_id`, grava resposta e decisão na mesma transação e altera o estado para consumida. A restrição única da pendência e da resposta reforça o comportamento.

A corrida/replay oficial pela API ainda não foi executada nesta etapa.
