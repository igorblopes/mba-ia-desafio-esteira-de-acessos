# Configuração e operação

Por padrão, o arquivo fica em var/esteira.sqlite3 relativo ao diretório de execução. NIMBUS_DATABASE_PATH permite informar caminho absoluto ou relativo; a extensão deve ser .db, .sqlite ou .sqlite3.

Inicialização:

    $env:PYTHONPATH='src'
    uv run python -c "from esteira_acessos.infrastructure.persistence import *; Database(DatabaseSettings.from_environment()).initialize()"

A inicialização é idempotente e não apaga dados. Bancos locais são ignorados pelo .gitignore e não devem ser versionados.
