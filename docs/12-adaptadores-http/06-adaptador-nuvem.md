# Adaptador de nuvem

Implementa criação, consulta por e-mail e remoção por identificador físico. Cada atribuição física preserva seu `id`. A nuvem não recebe chave de idempotência; o adaptador não repete criação após `504`.
