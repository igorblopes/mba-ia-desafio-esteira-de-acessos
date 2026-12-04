# Segurança e sanitização

`sanitizar_detalhe` remove valores associados a API keys, authorization,
bearer, tokens e senhas. A trilha não registra prompts secretos, headers ou
credenciais. A sanitização é defensiva e não substitui revisão de campos novos.
