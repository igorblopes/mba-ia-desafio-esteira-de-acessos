# Passo 17 — Suspensão, persistência e retomada

Status: **parcialmente concluído**.

O ADK continua sendo responsável pela sessão, eventos e `RequestInput`. Foi
adicionado um checkpoint persistente que correlaciona pedido e execução, além de
um serviço para registrar suspensão, recuperação, retomada e conclusão.

A prova `experimentos/adk/validar_retomada_processos.py` executa dois processos
distintos: o primeiro suspende, termina; o segundo reconstrói o serviço de
sessões e o `Runner`, recupera o mesmo interrupt e continua o workflow.

A homologação integral com o grafo de admissão, efeitos externos, API e
retomada após reinício no cenário oficial permanece para as etapas explicitamente
reservadas no brief.
