# Passo 16 — Aprovação humana

Status: **parcialmente concluído**.

Foi implementada a identificação determinística a partir do plano, a consulta
do gestor via MCP, a pendência persistente, o contrato estrito de resposta, o
consumo único e atômico, o registro da decisão e o nó ADK que emite `RequestInput`.

O cenário controlado comprovou reutilização da pendência, persistência da
decisão antes do retorno e rejeição de replay. A retomada completa de uma
execução interrompida, a coordenação final do grafo por fases e a API HTTP ficam
para os passos explicitamente reservados no brief.
