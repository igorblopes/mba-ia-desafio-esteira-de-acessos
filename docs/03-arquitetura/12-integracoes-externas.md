# 12. Integrações externas

## MCP

`DirectoryPort` encapsula cliente MCP para `listar_times`, `consultar_time`, `listar_cargos` e `consultar_colaborador`. Respostas `encontrado:false` viram pendência, não chute. Nenhum módulo da aplicação abre `dados/diretorio.json`.

## Adaptadores HTTP

`EmailGateway`, `GithubGateway`, `ChatGateway` e `CloudGateway` usam cliente assíncrono, URLs configuráveis, timeout por operação e retorno normalizado `{status, efeito, recurso, external_id}`. O gateway não decide retry sozinho: devolve evidência ao coordenador de resiliência.

Contratos detalhados e riscos foram comprovados em Passo 2; cada gateway deve preservar o alvo e o corpo na auditoria.

