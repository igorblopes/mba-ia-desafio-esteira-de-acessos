# 9. Integridade do repositório

Baseline: `a2057753ee553825ef3006f0f4ef18e0fc1f3267` para auditoria documental; commit-base oficial `9acdff9c08c2ad96c88c8c4a427e42e9c7823b4e`.

Verificação reproduzível: `git diff <BASELINE_SHA> -- dados/ nimbus/ testes/`, `git ls-files dados nimbus testes` e `Get-ChildItem -Recurse -File dados,nimbus,testes`.

Resultado até aqui: nenhum diff nas pastas protegidas; a estrutura nova está em `src/` e `docs/`, fora da fronteira protegida.

