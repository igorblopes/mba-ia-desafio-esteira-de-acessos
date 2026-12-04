# Hooks e plugins ADK

Na versão 2.2.0, `AuditPlugin` usa `before_run_callback`, `on_event_callback`
e `after_run_callback` de `BasePlugin`. O plugin é registrado na `App` pelo
`ADKWorkflowExecution`. A saída estruturada do agente não depende do plugin:
ela é registrada explicitamente pelo `InterpretationService`.
