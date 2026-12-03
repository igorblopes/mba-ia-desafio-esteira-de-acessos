# 7. Comandos de desenvolvimento

Configuração inicial: `git clone https://github.com/igorblopes/mba-ia-desafio-esteira-de-acessos.git`, `cd mba-ia-desafio-esteira-de-acessos`, `uv sync --locked`, `uv run python --version` e `uv tree`.

Serviços em terminais separados: `uv run nimbus-sistemas` e `uv run nimbus-diretorio`.

Verificações: `uv run pytest -q`, `uv run nimbus-verificar --pessoa marcos.vieira@nimbus.dev --time pagamentos --cargo engenheiro-de-software --nivel senior` e `git diff <BASELINE_SHA> -- dados/ nimbus/ testes/`.

Restaurar simuladores: `Invoke-RestMethod -Method Post http://localhost:8100/admin/reset`. Interromper serviços: `Ctrl+C`. Em conflito de portas, encerrar o processo que ocupa 8100/8765; não iniciar segunda instância padrão.

