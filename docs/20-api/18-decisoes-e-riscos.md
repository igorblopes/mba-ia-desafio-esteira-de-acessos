# Decisões e riscos

A API não fabrica respostas quando a fronteira de execução não está disponível;
retorna 503 para comandos. Isso mantém a honestidade do contrato, mas deixa a
homologação ponta a ponta dependente do Passo 21. A instrumentação completa da
trilha permanece dependente do Passo 22. Nenhuma alteração foi feita em
`dados/`, `nimbus/` ou `testes/`.
