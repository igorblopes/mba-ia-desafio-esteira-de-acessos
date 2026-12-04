# Backoff e duração

O backoff é exponencial limitado a 0,5s, iniciado em 0,05s, usando `asyncio.sleep`; o limite total padrão é 30s. Nenhuma transação de banco fica aberta durante espera ou chamada HTTP.
