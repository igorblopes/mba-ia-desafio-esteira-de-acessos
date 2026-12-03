# Geração determinística de e-mail

EmailCorporativo.a_partir_do_nome usa primeiro nome, último sobrenome, normalização Unicode, minúsculas, ponto e domínio nimbus.dev.

Exemplos validados: João Antônio da Silva → joao.silva@nimbus.dev; Ana Maria de Souza → ana.souza@nimbus.dev.

Nome vazio ou com menos de duas partes falha explicitamente. Não há regras inventadas para homônimos, colisões, readmissão ou sufixos.
