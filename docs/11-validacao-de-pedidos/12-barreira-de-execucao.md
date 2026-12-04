# Barreira de execução

`PedidoInterpretado` não possui autorização. Somente `PedidoAdmissaoValidado` ou `PedidoDesligamentoValidado` satisfazem o contrato de execução; `Pedido.validar_para_execucao` ainda exige plano. O motor de políticas recebe somente admissão validada.
