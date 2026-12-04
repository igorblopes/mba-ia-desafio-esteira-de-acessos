# Persistência

Cada tentativa é anexada à `OperacaoAcesso` e salva antes da chamada e após o resultado. O repositório SQLite existente preserva estado, tentativa, resultado e identificador externo para recuperação posterior.
