# Idempotência e replay

O consumo único da pendência continua sendo transacional no SQLite. As
operações externas permanecem protegidas pelos registros e chaves do Passo 13;
esta etapa não cria novas chaves nem reexecuta operações confirmadas. O replay
da resposta continua sendo rejeitado pelo estado consumida e pela restrição
única.
