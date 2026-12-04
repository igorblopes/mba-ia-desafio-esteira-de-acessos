# Resiliência

As estratégias dos Passos 13 e 18 reutilizam `ResilientOperationExecutor`.
Remoções ambíguas são reconciliadas por consulta; a nuvem consulta novamente as
atribuições físicas. A indisponibilidade transitória de e-mail é retentada sem
criar nova identidade lógica.
