# Revalidação e estados

Uma resposta consumida não conclui a validação: o pedido combinado deve voltar ao `PedidoValidator`. Resultado pendente corresponde a `AGUARDANDO_INFORMACOES`; resultado válido não muda automaticamente o pedido para concluído. A máquina existente impede provisionamento/revogação sem `pedido_validado` e plano.
