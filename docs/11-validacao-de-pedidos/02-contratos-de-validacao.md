# Contratos

`ResultadoValidacaoPedido` distingue `validado`, `aguardando_informacoes`, `invalido`, `ambiguo` e `falha_tecnica`. Problemas carregam campo, classificação, valor e informação necessária.

O validador rejeita estruturalmente intenção ausente e campos vazios. `pedido_validado` só pode existir com resultado `validado` e sem problemas.
