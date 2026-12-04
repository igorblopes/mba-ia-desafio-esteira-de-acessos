# Tratamento de falhas

AgentConfigurationError representa configuração ou credencial ausente. ModelExecutionError representa falha do Runner/Gemini. StructuredOutputError representa saída vazia, não JSON ou incompatível.

O timeout é limitado por asyncio.timeout. Não há retry automático nesta etapa; repetir uma chamada pode duplicar custo e deve ser decidido pelo serviço futuro com limites e observabilidade.
