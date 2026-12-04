# Matriz de idempotência

| Sistema | Estratégia | Evidência | Status |
|---|---|---|---|
| E-mail | 409 vira `ja_existente`; reconciliação por e-mail | adaptador e contrato revisados | isoladamente validado |
| GitHub | PUT e `ja_era_membro` | adaptador/simulador | isoladamente validado |
| Chat | mesma `chave_idempotencia` no header | 3×503, 1×201, 1 registro | validado no simulador |
| Nuvem | consulta antes e reconciliação após 504, sem retry genérico | 1 POST, consulta, 1 atribuição | validado no simulador |
