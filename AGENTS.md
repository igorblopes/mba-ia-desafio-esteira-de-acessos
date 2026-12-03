# Instruções de desenvolvimento

- Leia o enunciado e os documentos em `docs/01-analise-brief/`, `docs/02-engenharia-reversa/` e `docs/03-arquitetura/` antes de implementar.
- Preserve integralmente `dados/`, `nimbus/` e `testes/`.
- Não importe componentes do pacote `nimbus/` na solução.
- Não leia `dados/diretorio.json` diretamente; use o servidor MCP.
- Use `uv` e preserve a versão exata do Google ADK.
- Nunca versione `.env`, chaves, tokens, bancos ou logs locais.
- Preserve o contrato oficial da API.
- Mantenha a política de acessos determinística e fora do modelo.
- Não provisionar acesso sensível sem aprovação do gestor.
- Não repetir escrita ambígua sem reconciliação.
- Consulte os ADRs antes de alterar decisões arquiteturais.
- Diferencie evidência executada de hipótese e não declare garantias sem validação.
- Execute somente as atividades do passo atual e registre limitações.
