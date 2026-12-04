# Ciclo de vida

`DurableExecutionService` registra a execução, marca a suspensão quando o
`RequestInput` emite o interrupt, recupera a referência em outro processo,
valida o interrupt, marca a retomada e registra a conclusão. Nenhuma coroutine,
thread ou transação permanece aberta durante a espera humana.
