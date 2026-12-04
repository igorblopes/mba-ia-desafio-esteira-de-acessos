# ADK e sessões

InterpretationService cria App, Runner e sessão de execução, envia Content de usuário e captura eventos. A saída é extraída somente de partes textuais estruturadas e convertida para InterpretationResult com sessão, modelo, eventos e latência.

O serviço aceita session_service externo para futura sessão persistente. O agente não persiste pedido nem modifica estado de negócio.
