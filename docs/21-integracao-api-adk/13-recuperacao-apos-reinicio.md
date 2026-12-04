# Recuperação após reinício

Uma nova instância reconstrói `App`, `Runner` e `SqliteSessionService` a partir
do mesmo SQLite. O adaptador exige a associação pedido-sessão, recupera o
checkpoint e confere o interrupt antes de retomar; não cria sessão substituta.
