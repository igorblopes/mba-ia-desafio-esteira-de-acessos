# Prova entre processos

O script `validar_retomada_processos.py parent` inicia uma subprocesso para a
fase inicial e outro para a fase de retomada. A execução observada usou PID
`35164` na suspensão e PID `23376` na retomada, recuperou a mesma sessão e
produziu `{"decision": {"approved": true}}`.
