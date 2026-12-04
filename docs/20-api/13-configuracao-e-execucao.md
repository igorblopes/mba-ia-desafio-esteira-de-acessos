# Configuração e execução

Comando de desenvolvimento:

```bash
set PYTHONPATH=src
uv run uvicorn esteira_acessos.api.main:app --host 0.0.0.0 --port 8000
```

O banco usa `NIMBUS_DATABASE_PATH` ou `var/esteira.sqlite3`. A execução padrão
inicia a API e expõe os contratos, mas retorna 503 para comandos enquanto o
executor Runner/App não estiver composto.
