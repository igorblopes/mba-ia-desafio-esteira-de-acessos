# Mapeamento de estados

O domínio já traduz estados de espera para `aguardando_resposta`, conclusão para
`concluido` e falha definitiva para `falhou`. Estados técnicos não atravessam o
schema público. Pendência ativa é serializada; pendência consumida não reaparece.
