# Contratos de persistência

PedidoRepository, PendenciaRepository, OperacaoRepository e AuditoriaRepository são Protocol assíncronos em src/esteira_acessos/application/contracts.py.

PendenciaRepository.consumir_atomica explicita a necessidade de compare-and-set ou transação. Salvar pedido e consumir resposta podem exigir a mesma unidade transacional; implementação, banco e migrations ficam no Passo 7.
