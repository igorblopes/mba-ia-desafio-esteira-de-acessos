# Segurança e limites

tools=[] é uma proteção estrutural. O agente não possui ferramentas de criação, revogação, política, banco, arquivos, MCP ou auditoria.

Campos como acessos, aprovado, gestor, operações, idempotência e estado final são rejeitados pelo schema. A proteção foi validada com JSON controlado contendo campo indevido. Prompt injection é tratada como texto não confiável e não altera a instrução de sistema.
