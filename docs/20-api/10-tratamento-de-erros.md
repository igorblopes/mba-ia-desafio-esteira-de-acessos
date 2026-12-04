# Tratamento de erros

As rotas mapeiam pedido inexistente para 404, conflito de pendência para 409 e
executor indisponível para 503. Erros estruturais são tratados pelo FastAPI
como 422. Mensagens públicas não expõem stack trace, prompts ou credenciais.
