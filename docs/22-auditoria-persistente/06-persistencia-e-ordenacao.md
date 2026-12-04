# Persistência e ordenação

`registrar_novo` calcula `MAX(sequencia)+1` dentro de `BEGIN IMMEDIATE`, evitando
colisão entre ramos concorrentes. A recuperação ordena por sequência, horário e
evento. A tabela é append-only na aplicação; acontecimentos anteriores não são
sobrescritos.
