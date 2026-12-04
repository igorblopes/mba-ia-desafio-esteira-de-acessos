# Processamento de eventos

O stream assíncrono é consumido integralmente. A observação captura eventos,
último output, `invocation_id` e todos os `long_running_tool_ids`. Um interrupt
é persistido como suspensão; sem interrupt, o checkpoint é concluído. O último
texto do agente não é usado sozinho para declarar conclusão de negócio.
