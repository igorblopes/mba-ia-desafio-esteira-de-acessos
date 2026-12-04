# Evidências sanitizadas

Evidência produzida nesta etapa:

- prova `experimentos/adk/validar_retomada_processos.py` executada com SQLite em `var/pass24-adk-restart-validation-20261204.sqlite3`;
- processo inicial PID 20192 e processo de retomada PID 19676;
- mesma sessão `pass17-session-tiago` recuperada;
- decisão `approved=true` entregue ao workflow retomado;
- checkpoint final persistido como `concluida`.

O banco SQLite e credenciais não foram versionados. Os cenários HTTP oficiais não possuem evidência porque ficaram bloqueados pela composição ausente do executor.
