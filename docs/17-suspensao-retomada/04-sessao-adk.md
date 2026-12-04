# Sessão ADK

`create_adk_session_service` e a prova desta etapa usam
`SqliteSessionService` com caminho configurável. O `Runner` reconstruído recebe
o mesmo workflow, `app_name`, `user_id` e `session_id`; a resposta usa o mesmo
`FunctionResponse` associado ao interrupt original.
