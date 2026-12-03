# 06 — Nós e roteamento

`FunctionNode` executa lógica determinística sem modelo. O POC validou três rotas: `admissao`, `desligamento` e `invalido`, usando `EventActions(route=...)` e um mapa de edges com rota padrão.

Implicação: elegibilidade, autorização, idempotência e bloqueios devem ser nós determinísticos. O LLM pode sugerir uma intenção, mas não escolhe diretamente o próximo efeito.

