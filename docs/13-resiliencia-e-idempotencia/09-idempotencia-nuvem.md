# Nuvem

Não existe retry genérico para criação. A estratégia consulta previamente o papel e, após `504`, consulta novamente; se encontrar o identificador físico, conclui como já existente. O cenário oficial produziu apenas um `POST`.
