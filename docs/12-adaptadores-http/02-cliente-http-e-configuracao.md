# Cliente HTTP e configuração

O cliente usa `httpx.AsyncClient`, connection pooling e ciclo de vida assíncrono. Variáveis suportadas: `NIMBUS_SISTEMAS_BASE_URL`, `NIMBUS_HTTP_CONNECT_TIMEOUT`, `NIMBUS_HTTP_READ_TIMEOUT`, `NIMBUS_HTTP_WRITE_TIMEOUT` e `NIMBUS_HTTP_POOL_TIMEOUT`. Defaults: localhost:8100, 5s, 15s, 15s e 5s. Não há retry automático.
