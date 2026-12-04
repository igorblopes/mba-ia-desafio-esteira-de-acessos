# Retentativas

`RetryPolicy` limita a quatro tentativas, usa backoff exponencial de 0,05 s até 0,5 s e orçamento de 30 s. Apenas `FALHA_TRANSITORIA_SEM_EFEITO` é repetida. Resultados ambíguos seguem reconciliação; falhas permanentes encerram. O backoff usa `asyncio.sleep`.

O experimento de três `503` comprovou o limite necessário para o cenário oficial do chat.
