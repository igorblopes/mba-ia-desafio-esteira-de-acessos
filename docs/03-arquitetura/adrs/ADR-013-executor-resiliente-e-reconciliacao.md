# ADR-013 — Executor resiliente e reconciliação por sistema

Status: Aceita

## Decisão

Retry será centralizado em `ResilientOperationExecutor`, com quatro tentativas totais, backoff assíncrono limitado e persistência da tentativa antes da chamada externa. Resultados ambíguos não serão repetidos genericamente.

Cada sistema fornece sua reconciliação: e-mail consulta contas, GitHub consulta membros, chat consulta registros e nuvem consulta atribuições por e-mail. A nuvem nunca recebe novo `POST` automaticamente após `504`.

## Consequências

As operações lógicas permanecem estáveis e recuperáveis, mas a garantia continua limitada aos contratos dos simuladores; interrupções distribuídas fora desses contratos exigirão reconciliação operacional futura.
