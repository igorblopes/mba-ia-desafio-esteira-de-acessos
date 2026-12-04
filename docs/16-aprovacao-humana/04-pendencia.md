# Pendência persistente

`PendenciaAprovacao` permanece como tipo oficial e é gravada no SQLite antes de
`RequestInput`. O índice parcial existente impede duas pendências ativas para o
mesmo pedido; uma reexecução compatível recupera a pendência existente.
