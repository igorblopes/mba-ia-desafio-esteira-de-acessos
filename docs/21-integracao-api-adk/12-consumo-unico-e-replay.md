# Consumo único e replay

A pendência é consumida antes da retomada usando os métodos atômicos existentes.
Replays não encontram pendência ativa e retornam 409 antes de chamar o
executor. A decisão de aprovação também é persistida na mesma transação.
