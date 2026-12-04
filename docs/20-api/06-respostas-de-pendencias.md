# Respostas de pendências

O serviço confirma a associação entre pedido e pendência antes do consumo. Dados
faltantes usam `consumir_atomica`; aprovações usam
`consumir_aprovacao_atomica`, que registra resposta e decisão na mesma
transação. Pendência ausente, de outro pedido ou consumida retorna 409.
