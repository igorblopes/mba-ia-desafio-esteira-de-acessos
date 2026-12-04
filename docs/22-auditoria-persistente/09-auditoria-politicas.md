# Auditoria de políticas

O serviço de auditoria não calcula nem altera planos. A origem do plano deve ser
registrada pelo serviço de aplicação que executa o motor de políticas, com o
`pedido_id` e o hash da política. A composição completa desse registro ainda
não foi homologada pelos cenários oficiais.
